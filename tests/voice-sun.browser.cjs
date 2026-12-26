// Run with Playwright Chromium against the local website (not production).
const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const { once } = require('node:events');
const { spawn } = require('node:child_process');
const server = spawn('python3', ['-m', 'http.server', '8765', '--bind', '127.0.0.1', '--directory', 'website'], {stdio:'ignore'});
(async()=>{
  let browser;
  try {
    for (let i=0;i<50;i++){
      try {if ((await fetch('http://127.0.0.1:8765/')).ok) break;} catch {}
      await new Promise(r=>setTimeout(r,100));
    }
    browser=await chromium.launch({headless:true});
    for (const viewport of [{width:1440,height:900},{width:390,height:844},{width:320,height:568},{width:844,height:390}]) {
      const page=await browser.newPage({viewport, isMobile:viewport.width<500, hasTouch:viewport.width<500});
      await page.addInitScript(()=>{
        class FakeRecognition {
          constructor(){window.testRecognition=this;}
          start(){this.onstart();}
          stop(){this.onend();}
          speak(text,isFinal=false){
            this.onresult({resultIndex:0,results:[Object.assign([{transcript:text}],{isFinal})]});
          }
        }
        window.SpeechRecognition=FakeRecognition;
      });
      await page.goto('http://127.0.0.1:8765/',{waitUntil:'domcontentloaded'});
      await page.waitForFunction(()=>window.testRecognition?.onresult,{},{timeout:60000});
      const capsule=page.locator('.search-combo');
      const initial=await capsule.boundingBox();
      assert.equal(await page.locator('#voiceSun').isVisible(),false);
      await page.locator('#voiceSearchBtn').click();
      await page.evaluate(()=>window.testRecognition.speak('Advance meditation'));
      await page.locator('#voiceSunTranscript').waitFor({state:'visible'});
      assert.equal(await page.locator('#voiceSunTranscript').textContent(),'Advance meditation');
      const panel=await page.locator('.top-panel').boundingBox();
      const sun=await page.locator('#voiceSun').boundingBox();
      assert.deepEqual(await capsule.boundingBox(),initial,'capsule stays stationary');
      assert.ok(sun.y>=0 && sun.x>=0 && sun.x+sun.width<=viewport.width+1 && sun.y+sun.height<=panel.y+1,'sun fits above controls');
      const rays=await page.locator('.voice-sun-ray').evaluateAll(els=>els.map(el=>{
        const a=el.getAnimations()[0]; a.pause();
        a.currentTime=500;const first=getComputedStyle(el);const height=first.height, from=first.transform;
        a.currentTime=2000;const second=getComputedStyle(el);return {height, laterHeight:second.height, from,to:second.transform,duration:a.effect.getTiming().duration};
      }));
      assert.equal(rays.length,7);
      for(const r of rays){assert.equal(r.height,'10px');assert.equal(r.laterHeight,r.height);assert.notEqual(r.from,r.to);assert.equal(r.duration,3000);}
      await page.evaluate(()=>window.testRecognition.speak('AMP in Pune',true));
      assert.equal(await page.locator('#voiceSun').isVisible(),false);
      assert.equal(await page.locator('#searchInput').inputValue(),'AMP in Pune');
      await page.emulateMedia({reducedMotion:'reduce'});
      await page.locator('#voiceSearchBtn').click();
      assert.equal(await page.locator('.voice-sun-ray').first().evaluate(el=>getComputedStyle(el).animationName),'none');
      await page.locator('#voiceSearchBtn').click();
      assert.equal(await page.locator('#voiceSun').isVisible(),false);
      // Use a real current regular-course marker. Its popup must keep all
      // actions and fit the viewport, even on a narrow phone.
      await page.locator('#clearSearchBtn').click();
      await page.waitForFunction(()=>{const [shown,total]=document.querySelector('#stats').textContent.match(/\d+/g)||[];return shown && shown===total;},{},{timeout:15000});
      await page.evaluate(()=>{
        const e=courseMarkerEntries.find(e=>e.marker && e.course.course_id && e.course.course_fee && e.course.phone && e.course.register_url && activeMapMarkers.has(e.marker));
        if(!e)throw Error('regular course fixture missing');
        map.setView([e.lat,e.lng],16,{animate:false});
        markerCluster.zoomToShowLayer(e.marker,()=>e.marker.openPopup());
      });
      await page.locator('.course-popup-schedule').waitFor({state:'visible'});
      assert.ok(await page.locator('.course-popup-contribution').isVisible());
      assert.equal(await page.locator('.popup .buttons a').count(),3);
      assert.ok(await page.locator('.popup .course-share').isVisible());
      assert.ok(await page.locator('.popup').evaluate(el=>el.scrollWidth<=el.clientWidth+1),'popup does not overflow horizontally');
      await page.evaluate(()=>map.closePopup());
      await page.locator('#searchInput').fill('zzzzzzzzzz');
      await page.locator('#emptyResults').waitFor({state:'visible'});
      assert.equal(await page.locator('#emptyResultsOptions button').count(),0);
      assert.equal(await page.locator('#emptyResultsNearbyHint').isVisible(),false);
      await page.locator('#searchInput').fill('Bawa');
      await page.waitForFunction(()=>document.querySelector('#emptyResults').hidden && !document.querySelector('#stats').textContent.startsWith('0 of '),{},{timeout:15000});
      assert.ok(await page.evaluate(()=>allCourses.every(c=>c.is_ashram_programme || !isKailashRegularVenue(c))));
      assert.ok(await page.evaluate(()=>{
        const supplements=allCourses.filter(c=>c.ashram_source==="regular_verified_kailash");
        return supplements.every(c=>{
          const links=getKailashCourseLinks(c);
          const wrapper=document.createElement('div');
          wrapper.innerHTML=createAshramProgrammePanel("Kailash Ashram",[{course:c}]);
          const register=wrapper.querySelector('a.ashram-course-action');
          const teacherMeta=[...wrapper.querySelectorAll('.ashram-course-meta')].find(el=>el.textContent.startsWith('Teacher:'));
          return c.is_ashram_programme && c.ashram_registry_name==="Kailash Ashram" &&
            links.registration===c.register_url && register?.href===c.register_url && register?.textContent==="Register" &&
            (!c.teachers || !!teacherMeta);
        });
      }));

      console.log('PASS',viewport.width+'x'+viewport.height);
      await page.close();
    }
  } finally {
    if(browser)await browser.close();
    server.kill();
  }
})().catch(error=>{console.error(error);process.exitCode=1;});
