const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const html=fs.readFileSync('website/index.html','utf8');
test('control dock keeps all existing functional IDs exactly once',()=>{
 for(const id of ['map','stats','searchInput','clearSearchBtn','voiceSearchBtn','courseFilterTrigger','courseFilterOptions','courseFilterMenu','ashramCoursesBtn','citySuggestions','emptyResults']){
  assert.equal((html.match(new RegExp('id="'+id+'"','g'))||[]).length,1,id);
 }
 assert.match(html,/<button class="map-action near-me-action"[^>]+onclick="goToMyLocation\(\)"/);
 assert.match(html,/<button id="ashramCoursesBtn"[\s\S]*?role="switch" aria-checked="false"/);
 assert.match(html,/id="stats" class="count-pill" role="status" aria-live="polite"/);
});
test('layout supports narrow phones, safe areas, keyboard and landscape',()=>{
 assert.match(html,/@media \(max-width: 360px\)/);
 assert.match(html,/env\(safe-area-inset-bottom, 0px\) \+ var\(--keyboard-inset, 0px\)/);
 assert.match(html,/window\.matchMedia\("\(max-width: 600px\)"\)\.matches \? 4 : INDIA_OVERVIEW_ZOOM/);
 assert.match(html,/paddingBottomRight: window\.matchMedia\("\(max-width: 800px\)"\)\.matches \? \[32, 178\]/);
});
