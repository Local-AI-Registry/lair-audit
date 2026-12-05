// A check lair-api couldn't score (st: null) reads "Not scored": counted on its own ("N not scored" beside the totals),
// grey in the checks wheel, left out of the gaps (story and intro) (lair-api mocked). Run from _build: tests/serve.sh node tests/notscored.js
const {chromium}=require('playwright');const fs=require('fs');(async()=>{const b=await chromium.launch();let bad=0;const fail=(...a)=>{bad++;console.log('FAIL',...a)};
const U='http://localhost:9314/ai-audit/',D=__dirname+'/shots/',SET=JSON.parse(fs.readFileSync(__dirname+'/../../sets/illume-med-spa.json','utf8'));
const wm=SET.ct.find(c=>c.c==='Web management');wm.st=null;wm.i='Our speed test timed out, so this wasn\'t scored.';const WI=SET.ct.indexOf(wm);
const CORS={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*'};
const p=await b.newPage({viewport:{width:1440,height:810}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.route('**/audits/**',r=>r.fulfill({status:200,headers:CORS,contentType:'application/json',body:JSON.stringify({id:'NS1',status:'done',slug:'illume-med-spa',d:SET})}));
await p.goto(U);await p.evaluate(()=>{localStorage.clear();localStorage.setItem('lair-intro:a:NOTSCORED1','1')});
await p.goto(U+'?audit=NOTSCORED1#story');await p.waitForTimeout(1500);
const st=await p.$eval('#st-hold-1',e=>e.innerText).catch(()=>'');
if(!/1 not scored/.test(st))fail('story totals have no "1 not scored":',st.slice(0,200));
const fixes=await p.$$eval('#stage .sthc',e=>e.map(x=>x.innerText).join('|'));if(/Website|Web management/.test(fixes))fail('story lists the unscored check as a gap');
const grey=await p.$$eval('#stage .stwhl li.s-u span',e=>e.map(x=>x.textContent));if(grey.join()!=='Website'&&grey.join()!=='Web management')fail('unscored check not grey in the checks wheel:',grey);
await p.screenshot({path:D+'notscored-story.png',fullPage:true});
await p.goto(U+'?audit=NOTSCORED1&intro=1#scan');await p.waitForTimeout(1500);
for(let k=0;k<8&&await p.$('.lintro .lnext:not([hidden])');k++){const t=await p.$eval('.lintro .lscene',e=>e.innerText);if(/The 11 checks/i.test(t)){if(!/1 not scored/.test(t))fail('intro chips:',t);break}await p.click('.lintro .lnext');await p.waitForTimeout(400)}
if(errs.length)fail('script errors',errs);console.log(bad?bad+' problems':'all good');await b.close();process.exit(bad?1:0)})();
