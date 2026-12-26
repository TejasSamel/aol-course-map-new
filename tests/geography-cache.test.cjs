const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
function scenario(fetch, cached, put=async()=>{}) {
  const handlers={};
  const cache={match:async()=>cached,put};
  vm.runInNewContext(fs.readFileSync('website/service-worker.js','utf8'),{URL,fetch,caches:{open:async()=>cache,match:async()=>cached},self:{location:{origin:'https://example.org'},addEventListener:(n,f)=>handlers[n]=f}});
  let result;
  handlers.fetch({request:{method:'GET',url:'https://example.org/course_map_data.json'},respondWith:p=>result=p});
  return result;
}
const fresh={ok:true,type:'basic',clone(){return this},data:'fresh'};
const stale={ok:true,data:'stale'};
test('online course data wins over stale cached coordinates',async()=>{
  let cached;
  const result=await scenario(async(_r,options)=>{assert.equal(options.cache,'no-cache');return fresh;},stale,async(_r,r)=>{cached=r});
  assert.equal(result,fresh); assert.equal(cached,fresh);
});
test('offline or server failure falls back to previous dataset',async()=>{
  assert.equal(await scenario(async()=>{throw Error('offline')},stale),stale);
  assert.equal(await scenario(async()=>({ok:false}),stale),stale);
});
test('cache write failure does not override fresh coordinates',async()=>{
  assert.equal(await scenario(async()=>fresh,stale,async()=>{throw Error('quota')}),fresh);
});
