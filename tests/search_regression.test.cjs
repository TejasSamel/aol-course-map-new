const {test}=require('node:test');
const assert=require('node:assert/strict');
const a=require('./search_harness.cjs');
const ids=q=>new Set(a.run(q).rows);
const eligible=a.allCourses.filter(c=>a.getCoursePresentation(c));
test('Exact cities outrank similar spellings; canonical city aliases are identical',()=>{
 for(const city of ['raipur','vasai','vellore','mangalore','anand','dwarka']){
   if(a.citySuggestionIndex.some(x=>x.city.toLowerCase()===city)) assert.equal(a.run(city).smart.location,city);
 }
 for(const [alias,canonical] of [['Baroda','Vadodara'],['Bangalore','Bengaluru'],['Mysuru','Mysore'],['Gurgaon','Gurugram'],['Dombivli','Dombivali']]) assert.deepEqual(ids(alias),ids(canonical),alias);
});
test('Exact teachers are not replaced by course words or aliases',()=>{
 for(const teacher of ['utkarsh gupta','balachandran mp','ravinderpal bawa','ekta haresh panjwani']){
  if(a.knownTeacherSearchNames.includes(teacher)) {
   assert.deepEqual(a.parseSmartCourseSearch(teacher).teacherAll,[teacher]);
   assert.ok(a.run(teacher).rows.length,teacher);
  }
 }
 for(const [alias,name] of [['Bawa','Khurshed Batliwala'],['Yogi Umesh','Umesh Pradhan'],['Kashi Bhaiya','Swami Kaushik']]){
   assert.deepEqual(ids(alias),ids(name),alias);
 }
});
test('All includes classified categories; focused selection remains narrow',()=>{
 assert.equal(a.run('').rows.length,eligible.length);
 for(const category of new Set(eligible.map(c=>a.getCoursePresentation(c).category))){
   if(category==='Ashram Programmes')continue;
   const found=ids(category);
   for(const c of eligible.filter(c=>a.getCoursePresentation(c).category===category))assert.ok(found.has(c),category);
 }
 const focused=a.run('',null,['Happiness Program']).rows;
 assert.ok(focused.every(c=>a.getCoursePresentation(c).category==='Happiness Program'));
});
test('All currently populated campuses; Rishikesh umbrella and campus aliases',()=>{
 for(const c of new Set(eligible.filter(c=>c.is_ashram_programme).map(c=>c.ashram_registry_name))){
  const found=ids(c);
  for(const row of eligible.filter(x=>x.ashram_registry_name===c))assert.ok(found.has(row),c);
 }
 for(const [alias,canonical] of [['Triveni Ashram','Pune Ashram'],['Gujrat Ashram','Vasad Ashram'],['Kailash Ashram','Dharamshala Ashram']])assert.deepEqual(ids(alias),ids(canonical),alias);
});
test('Calendar validity, explicit range and supported relative qualifiers',()=>{
 for(const q of ['31 February 2027','29 February 2027','30 Feb to 2 Mar 2027','2 Feb 2027 to 1 Feb 2027']){
  assert.equal(a.parseSmartCourseSearch(q).invalidDate,true,q);assert.equal(a.run(q).rows.length,0,q);
 }
 assert.equal(a.parseCourseDate('2027-02-29'),null);
 assert.ok(a.parseCourseDate('2028-02-29'));
 const date=a.parseSmartCourseSearch('30 Jan to 1 Feb 2027').dateRange;
 assert.equal(date.from.getMonth(),0);assert.equal(date.from.getDate(),30);
 assert.equal(date.to.getMonth(),1);assert.equal(date.to.getDate(),1);
 for(const q of ['today','tomorrow','this week','next week','January 2027','after Holi week'])assert.ok(a.parseSmartCourseSearch(q).dateRange,q);
});
test('Combined city OR, no unrelated results, nearby coordinates and negative tests',()=>{
 const q='AMP in Pune or Nagpur', smart=a.parseSmartCourseSearch(q);
 assert.deepEqual(smart.locations,['pune','nagpur']);
 assert.ok(a.run(q).rows.every(c=>a.getCoursePresentation(c).category==='Advance Meditation Program'));
 assert.ok(a.run('DSN Bangalore Ashram').rows.every(c=>c.ashram_registry_name==='Bangalore Ashram'&&a.getCoursePresentation(c).category==='DSN'));
 assert.equal(a.run('zzzzzzzzzz').rows.length,0);
 assert.equal(a.run('31 February 2027',{lat:19.07,lng:72.87}).rows.length,0);
 const near=a.run('upcoming near me',{lat:19.07,lng:72.87});
 assert.ok(near.smart.isNearMe);
 const nearby=a.run('Happiness in Turbhe');
 assert.ok(nearby.rows.every(c=>a.getCoursePresentation(c).category==='Happiness Program'));
});
test('Known voice transcription normalizations, without real microphone',()=>{
 const pairs=[['DSL','DSN'],['DSM','DSN'],['BSNL','DSN'],['Dynamism for Self and Nation','DSN'],['Advance Meditation Course','AMP'],['Advance Course','AMP'],['Sahaj Samadhi Dhyan Yoga','Sahaj'],['Mantra Meditation','Sahaj'],['Sri Sri Yoga','SSY'],['Sri Sri Sanskar Kendra','SSSK'],['Sanskar Kendra','SSSK'],['Happiness Program','HP'],['Breath Meditation Workshop','HP'],['Part 1 Course','HP'],['Basic Course','HP'],['Utkarsh Yoga','UY'],['Medha Yoga','MY'],['Intuition Process','IP'],['Intuition Course','IP'],['Prajna Yoga','IP']];
 for(const [input,output] of pairs)assert.equal(a.normalizeVoiceCourseWords(input+' in Mumbai'),output+' in Mumbai',input);
 assert.equal(a.normalizeVoiceCourseWords('BSNL customer care'),'BSNL customer care');
 assert.equal(a.parseSmartCourseSearch('MP in Kerala').category,'Advance Meditation Program');
});
test('Every indexed course alias and special programme label returns its matching records',()=>{
 for(const term of a.knownCourseSearchTerms){
  const expected=eligible.filter(c=>{const p=a.getCoursePresentation(c);return p.category===term.category&&p.label===term.label});
  const found=ids(term.term);
  for(const c of expected)assert.ok(found.has(c),term.term+' misses '+c.title);
 }
});
test('Exact duplicate VVMVP events prefer the Ashram record; unrelated batches remain',()=>{
 const sample=eligible.find(c=>c.is_ashram_programme&&String(c.register_url).includes('/events/'));
 if(!sample)return;
 const regular={...sample,is_ashram_programme:false,register_url:sample.register_url.replace(/\/$/,'')};
 const different={...regular,register_url:'https://programs.vvmvp.org/events/999999999999/'};
 assert.deepEqual(a.deduplicateCrossSourceCourses([regular,sample,different]),[sample,different]);
 assert.deepEqual(a.deduplicateCrossSourceCourses([regular,different]),[regular,different]);
 const key=c=>String(c.register_url).match(/^https?:\/\/programs\.vvmvp\.org\/events\/(\d+)(?:[/?#]|$)/i)?.[1];
 const ashramKeys=new Set(eligible.filter(c=>c.is_ashram_programme).map(key).filter(Boolean));
 assert.ok(eligible.filter(c=>!c.is_ashram_programme).every(c=>!ashramKeys.has(key(c))));
});
test('Distinctive full Ashram titles are searchable without treating title words as locations',()=>{
 const normalize=s=>String(s).toLowerCase().replace(/[^a-z0-9]+/g,' ').trim();
 const titles=new Set(eligible.filter(c=>c.is_ashram_programme).map(c=>c.title).filter(t=>normalize(t).split(' ').length>=4&&!a.knownCourseSearchTerms.some(item=>item.term===normalize(t))));
 for(const title of titles){
  const found=ids(title);
  for(const c of eligible.filter(c=>c.is_ashram_programme&&normalize(c.title)===normalize(title))) assert.ok(found.has(c),title);
 }
});
