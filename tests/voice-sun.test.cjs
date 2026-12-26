const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const html = fs.readFileSync('website/index.html', 'utf8');
const source = html.slice(html.indexOf('        const voiceSearchButton ='), html.indexOf('        // Put the cursor in the city search'));
function harness({supported = true, startFails = false} = {}) {
  let recognition, click, dispatched = 0, nextTimer = 0;
  const timers = new Map();
  const sun = {hidden: true}, transcript = {textContent: 'Listening…'};
  const button = {classList: {add(){}, remove(){}}, setAttribute(){}, addEventListener(_, action){click = action;}};
  const input = {value:'', dataset:{resolvedCity:'old'}, dispatchEvent(){dispatched++;}};
  class Recognition {
    constructor(){recognition = this;}
    start(){if(startFails) throw Error('start rejected'); this.onstart();}
    stop(){this.onend();}
  }
  const window = {SpeechRecognition: supported ? Recognition : undefined,
    setTimeout(fn, ms){timers.set(++nextTimer, {fn,ms});return nextTimer;}, clearTimeout(id){timers.delete(id);}};
  vm.runInNewContext(source, {window, document:{getElementById:id=>({voiceSearchBtn:button,voiceSun:sun,voiceSunTranscript:transcript}[id])},
    citySearchInput:input, clean:s=>String(s??'').trim().replace(/\s+/g,' '), SEARCH_CITY_CENTRES:{Pune:{}},
    knownCourseSearchTerms:[{term:'amp'}],knownTeacherSearchNames:[],fuzzyWordMatch:(a,b)=>a===b,
    Event:class {}, console:{warn(){}}});
  const result=(text,isFinal=false)=>Object.assign([{transcript:text}],{isFinal});
  return {sun,transcript,button,input,recognition,click:()=>click(),result,
    emit:(results,resultIndex=0)=>recognition.onresult({results,resultIndex}),dispatched:()=>dispatched,
    runTimer:ms=>{const entry=[...timers].find(([,t])=>t.ms===ms);assert.ok(entry);timers.delete(entry[0]);entry[1].fn();}};
}
test('sun is independent of the capsule, with seven fixed rays and reduced motion',()=>{
  assert.match(html, /id="voiceSun" class="voice-sun" hidden/);
  assert.ok(html.indexOf('id="voiceSun"') < html.indexOf('<div class="search-combo">'));
  assert.equal((html.match(/<span class="voice-sun-ray">/g)||[]).length,7);
  assert.match(html,/animation: voiceSunRise 3s linear var\(--delay\) infinite/);
  assert.match(html,/100% \{ transform: translateY\(-58px\); opacity: 0; \}/);
  assert.match(html,/\.voice-sun-ray \{ animation: none; transform: translateY\(-29px\)/);
});
test('interim words float independently; final course + city submits automatically',()=>{
  const h=harness(); assert.equal(h.sun.hidden,true); h.click(); assert.equal(h.sun.hidden,false);
  h.emit([h.result('Advance meditation')]); assert.equal(h.transcript.textContent,'Advance meditation'); assert.equal(h.input.value,'');
  h.emit([h.result('Advance meditation program in Pune',true)]);
  assert.equal(h.sun.hidden,true); assert.equal(h.input.value,'Advance meditation program in Pune'); assert.equal(h.dispatched(),1);
});
test('interim replacement, final parts, manual stop and fresh session',()=>{
  const h=harness();h.click(); h.emit([h.result('AMP',true),h.result('in')]);
  assert.equal(h.transcript.textContent,'AMP in');
  h.emit([h.result('AMP',true),h.result('near')],1);assert.equal(h.transcript.textContent,'AMP near');
  h.click(); assert.equal(h.sun.hidden,true);assert.equal(h.input.value,'AMP');
  h.click();assert.equal(h.transcript.textContent,'Listening…');assert.equal(h.sun.hidden,false);
});
test('pause restarts and idle timeout hide the overlay',()=>{
  const h=harness();h.click();h.emit([h.result('AMP',true)]);h.recognition.onend();
  assert.equal(h.sun.hidden,true);h.runTimer(250);assert.equal(h.sun.hidden,false);assert.equal(h.transcript.textContent,'AMP');
  h.runTimer(2500); assert.equal(h.sun.hidden,true);assert.equal(h.input.value,'AMP');
});
test('permission denial, unsupported speech and failed start do not leave sun visible',()=>{
  let h=harness();h.click();h.recognition.onerror({error:'not-allowed'});assert.equal(h.sun.hidden,true);
  h=harness({supported:false});assert.equal(h.button.disabled,true);assert.equal(h.sun.hidden,true);
  h=harness({startFails:true});h.click();assert.equal(h.sun.hidden,true);
});
