// The intro story on saved audit links (lair-api mocked). Full audits are team-only, so it opens only with ?intro=1 (reps); it waits for Next on each scene, never opens without ?intro=1,
// every scene fits its card on a laptop and full screen on a phone, its buttons land on Score and the Summary, and
// "Watch the intro" on the Summary replays it. Run from _build: tests/serve.sh node tests/intro.js [<slug> ...]
const {chromium,devices}=require('playwright');const fs=require('fs');(async()=>{const b=await chromium.launch();let bad=0;const fail=(...a)=>{bad++;console.log('FAIL',...a)};
const U='http://localhost:9314/ai-audit/',D=__dirname+'/shots/';
const slugs=process.argv.slice(2).length?process.argv.slice(2):fs.readdirSync(__dirname+'/../../sets').map(f=>f.replace(/\.json$/,''));
const CORS={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*'};
async function open(slug,opt){const c=await b.newContext(opt.dev||{viewport:{width:1440,height:810}});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));p.errs=errs;
 const SET=JSON.parse(fs.readFileSync(__dirname+'/../../sets/'+slug+'.json','utf8'));
 await p.route('**/audits/**',r=>r.fulfill({status:200,headers:CORS,contentType:'application/json',body:JSON.stringify({id:'AUD'+slug.length,status:'done',slug,d:SET,finished:'2026-11-20T10:00:00+00:00'})}));
 await p.goto(U);await p.evaluate(()=>localStorage.setItem('lair-team','test-key'));
 await p.goto(U+'?audit=AUD'+slug.length+'x'+(opt.plain?'':'&intro=1')+'#scan');await p.waitForTimeout(1500);return p}
const fits=p=>p.evaluate(()=>{const c=document.querySelector('.lintro .lic'),s=document.querySelector('.lintro .lscene');if(!c)return 'no intro';const r=c.getBoundingClientRect(),o=[];
 if(s.scrollHeight>s.clientHeight+3)o.push('scene scrolls '+(s.scrollHeight-s.clientHeight));
 s.querySelectorAll('*').forEach(e=>{if(e.closest('.lswp'))return;const q=e.getBoundingClientRect();if(q.width&&(q.right>r.right+2||q.bottom>r.bottom+2||q.left<r.left-2))o.push(e.tagName+'.'+String(e.className.baseVal??e.className).slice(0,20))});return o.slice(0,4)});
const BADTXT=/NaN|undefined|\bnull\b/;
for(const s of slugs){
 for(const [mode,dev] of [['laptop',null],['phone',devices['iPhone 13']]]){
  const p=await open(s,{dev});const n=await p.$$eval('.lintro .lprog i',x=>x.length).catch(()=>0);
  if(!n){fail(s,mode,'intro did not open');await p.context().close();continue}
  if(mode==='phone'){const full=await p.evaluate(()=>{const r=document.querySelector('.lintro .lic').getBoundingClientRect();return r.width>=innerWidth-1&&r.height>=innerHeight-1});if(!full)fail(s,'phone: not full screen')}
  await p.waitForTimeout(7000);const c1=await p.$eval('.lintro .lcount',e=>e.textContent);if(c1!=='1 of '+n)fail(s,mode,'moved on by itself:',c1);
  await p.click('.lintro .lnext');await p.waitForTimeout(500);const c2=await p.$eval('.lintro .lcount',e=>e.textContent);if(c2!=='2 of '+n)fail(s,mode,'Next did not advance:',c2);
  await p.click('.lintro .lback');await p.waitForTimeout(500);
  for(let k=0;k<n;k++){await p.waitForTimeout(k?1900:2200);const t=await p.$eval('.lintro .lscene',e=>e.innerText);if(BADTXT.test(t))fail(s,mode,'scene',k,'bad text:',t.slice(0,160));
   const o=await fits(p);if(o.length)fail(s,mode,'scene',k,'spills:',o);if(s===slugs[0])await p.screenshot({path:D+'intro-'+mode+'-'+k+'.png'});
   if(k<n-1)await p.keyboard.press('ArrowRight')}
  if(await p.evaluate(()=>location.hash)!=='#scan')fail(s,mode,'arrow keys moved the audit behind the intro');
  await p.click('.lintro [data-lgo="sum"]');await p.waitForTimeout(600);
  if(await p.$('.lintro'))fail(s,mode,'intro did not close');
  const at=await p.evaluate(()=>location.hash+' '+(document.querySelector('#stage .kick')||{}).textContent);if(!/#prop/.test(at)||!/Executive summary/.test(at))fail(s,mode,'summary button did not open the summary:',at);
  await p.goto(U+'?audit=AUD'+s.length+'x&intro=1#prop');await p.waitForTimeout(1200);if(await p.$('.lintro .lskip'))await p.click('.lintro .lskip');await p.waitForTimeout(400);await p.waitForTimeout(1200);const wb=await p.$('[data-intro]');if(!wb)fail(s,mode,'no Watch the intro link');else{await wb.click();await p.waitForTimeout(500);if(!await p.$('.lintro'))fail(s,mode,'Watch the intro did not open it');
   await p.click('.lintro .lskip');await p.waitForTimeout(400);if(await p.$('.lintro'))fail(s,mode,'Skip did not close it')}
  if(p.errs.length)fail(s,mode,'script errors',p.errs);await p.context().close()}
 const r=await open(s,{plain:1});if(await r.$('.lintro'))fail(s,'intro shown without ?intro=1');await r.context().close();
 const d=await b.newPage();await d.goto(U+'?b='+s+'#score');await d.waitForTimeout(1500);if(await d.$('.lintro'))fail(s,'intro shown on a demo link');await d.close();
 console.log(s,'checked')}
console.log(bad?bad+' problems':'all good');await b.close();process.exit(bad?1:0)})();
