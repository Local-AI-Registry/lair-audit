// A check lair-api couldn't score (st: null) reads "Not scored": counted on its own ("N not scored" beside the totals),
// grey in the Blueprint, left out of the story's gaps (lair-api mocked). Run from _build: tests/serve.sh node tests/notscored.js
const {chromium}=require('playwright');const fs=require('fs');(async()=>{const b=await chromium.launch();let bad=0;const fail=(...a)=>{bad++;console.log('FAIL',...a)};
const U='http://localhost:9314/ai-audit-story/',D=__dirname+'/shots/',SET=JSON.parse(fs.readFileSync(__dirname+'/../../../ai-audit-story/sets/illume-med-spa.json','utf8'));
const wm=SET.ct.find(c=>c.c==='Web management');wm.st=null;wm.i='Our speed test timed out, so this wasn\'t scored.';const WI=SET.ct.indexOf(wm);
const CORS={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*'};
const p=await b.newPage({viewport:{width:1440,height:810}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.route('**/audits/**',r=>r.fulfill({status:200,headers:CORS,contentType:'application/json',body:JSON.stringify({id:'NS1',status:'done',slug:'illume-med-spa',d:SET})}));
await p.goto(U);await p.evaluate(()=>{localStorage.clear()});
// full audits are team-only: without a key ?audit= goes to the preview (/a/<id>/) and never asks lair-api; a key lair-api refuses does the same
{let asked=0;const cnt=r=>{if(/\/audits\//.test(r.url()))asked++};p.on('request',cnt);
 await p.goto(U+'?audit=NOTSCORED1#story');await p.waitForTimeout(1200);if(!/\/a\/NOTSCORED1\/$/.test(p.url()))fail('no key did not open the preview:',p.url());if(asked)fail('no key still asked lair-api');
 await p.route('**/audits/**',r=>r.fulfill({status:401,headers:CORS,contentType:'application/json',body:'{"detail":"key"}'}));
 await p.goto(U);await p.evaluate(()=>localStorage.setItem('lair-team','bad-key'));await p.goto(U+'?audit=NOTSCORED1#story');await p.waitForTimeout(1200);
 if(!/\/a\/NOTSCORED1\/$/.test(p.url()))fail('refused key did not open the preview:',p.url());
 await p.goto(U);if(await p.evaluate(()=>localStorage.getItem('lair-team')))fail('refused key was kept');p.off('request',cnt);await p.unroute('**/audits/**')}
await p.route('**/audits/**',r=>r.fulfill({status:200,headers:CORS,contentType:'application/json',body:JSON.stringify({id:'NS1',status:'done',slug:'illume-med-spa',d:SET})}));
await p.evaluate(()=>{localStorage.setItem('lair-team','test-key')});
await p.goto(U+'?audit=NOTSCORED1#story');await p.waitForTimeout(1500);
const st=await p.$eval('#st-hold-1',e=>e.innerText).catch(()=>'');
if(!/1 not scored/.test(st))fail('story totals have no "1 not scored":',st.slice(0,200));
const fixes=await p.$$eval('#stage .sthc',e=>e.map(x=>x.innerText).join('|'));if(/Website|Web management/.test(fixes))fail('story lists the unscored check as a gap');
const grey=await p.$$eval('#stage .stbp li.s-u span',e=>e.map(x=>x.textContent));if(!['Website','Web management','Website care'].includes(grey.join()))fail('unscored check not grey in the Blueprint:',grey);
await p.screenshot({path:D+'notscored-story.png',fullPage:true});
await p.goto(U+'?audit=NOTSCORED1&intro=1#scan');await p.waitForTimeout(1500);if(await p.$('.lintro'))fail('the old intro story opened');
if(!await p.$('#stage .qcard'))fail('no intake question on the Scan screen of an audit link (no team key)');
await p.click('[data-go="story"]');await p.waitForTimeout(900);const top=await p.evaluate(()=>[location.hash,Math.round(scrollY)]);if(top[0]!=='#story'||top[1]>5)fail('See your score did not open the story at the top:',top);
if(errs.length)fail('script errors',errs);console.log(bad?bad+' problems':'all good');await b.close();process.exit(bad?1:0)})();
