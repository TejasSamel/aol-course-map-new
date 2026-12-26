const a=require('./search_harness.cjs');
const eligible=a.allCourses.filter(c=>a.getCoursePresentation(c));
const groups=(rows,key)=>{const m=new Map();for(const c of rows)for(const k of key(c))if(k){if(!m.has(k))m.set(k,[]);m.get(k).push(c);}return m;};
const teacherGroups=groups(eligible,c=>String(c.teachers||'').split(/[,;|&]+/).map(a.normalizeTeacherSearchName).filter(x=>x.length>=3));
const cities=groups(eligible,c=>[a.canonicalCityName(c.city).toLowerCase()]);
const ashrams=groups(eligible.filter(c=>c.is_ashram_programme),c=>[c.ashram_registry_name]);
const types=groups(eligible,c=>[a.getCoursePresentation(c)?.category]);
const fails={teacher:[],city:[],ashram:[],category:[]};
const stats={};
for(const [name,grp] of Object.entries({teacher:teacherGroups,city:cities,ashram:ashrams,category:types})){
  const eligibleGrp=name==='city'?new Map(a.citySuggestionIndex.map(x=>[x.city.toLowerCase(),grp.get(x.city.toLowerCase())||[]])):name==='teacher'?new Map(a.knownTeacherSearchNames.map(x=>[x,grp.get(x)||[]])):name==='category'?new Map([...grp].filter(([k])=>k!=='Ashram Programmes')):grp;
  let checked=0,missing=0;
  for(const [query,rows] of eligibleGrp){
    const r=a.run(query); const present=new Set(r.rows);const miss=rows.filter(x=>!present.has(x));
    if(miss.length){missing+=miss.length;fails[name].push({query,expected:rows.length,found:r.rows.length,missing:miss.length,smart:{category:r.smart?.category,teacher:r.smart?.teacher,location:r.smart?.location,ashramCampus:r.smart?.ashramCampus,state:r.smart?.state},example:miss[0]?.title});}
    checked++;
  }
  stats[name]={checked,failed:fails[name].length,missing};
}
console.log(JSON.stringify({eligible:eligible.length,total:a.allCourses.length,stats,fails:Object.fromEntries(Object.entries(fails).map(([k,v])=>[k,v.sort((a,b)=>b.missing-a.missing)]))},null,2));
