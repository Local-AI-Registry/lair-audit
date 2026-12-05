// Every business, three ways: no answers, all answers, and with a friends-and-family code (lair-api mocked).
// The decision screens (Rivals, Worth it?, Plan, Proposal) must never show NaN, undefined, null or $0, and must keep their key lines.
// Run from _build: tests/serve.sh node tests/fallback.js <slug> [<slug> ...]   (no slugs = every demo business)
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const fs=require('fs');
const slugs=process.argv.slice(2).length?process.argv.slice(2):fs.readdirSync(__dirname+'/../../sets').map(f=>f.replace(/\.json$/,''));
const U='http://localhost:9314/ai-audit/',D=__dirname+'/shots/';let bad=0;const fail=(...a)=>{bad++;console.log('FAIL',...a)};
const ALL={role:'The owner',rival:'',agency:'Yes, they just started',grow:['Botox'],spend:400,visits:2.5,margin:40,newpm:20,source:'Google',mspend:2000,goal:'Beat a competitor'};
const FF={valid:true,code:'LAIRFF90',label:'$1,500 off for 3 months',name:'Friends and family',amount_off:150000,percent_off:null,duration:'repeating',duration_in_months:3,program:'ff',redeem_by:null};
const BADTXT=/NaN|undefined|\bnull\b|\$0(?![\d,])/;
for(const s of slugs){
 for(const mode of ['none','all','promo']){
  const p=await b.newPage({viewport:{width:1440,height:810}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
  await p.route('**/billing/promo',r=>r.fulfill({status:200,contentType:'application/json',body:JSON.stringify(FF)}));
  await p.route('**/billing/config',r=>r.fulfill({status:200,contentType:'application/json',body:'{"off":1}'}));
  await p.goto(U+'?b='+s+'#score');await p.waitForTimeout(700);
  await p.evaluate(([k,m,A])=>{localStorage.removeItem('lair-ans:b:'+k);localStorage.removeItem('lair-promo:b:'+k);if(m==='all'){const a=Object.assign({},A);a.rival=(typeof WHO!=='undefined'&&WHO[1])||'Someone';localStorage.setItem('lair-ans:b:'+k,JSON.stringify(a))}},[s,mode,ALL]);
  for(const ch of ['sum','value','worth','plan','prop']){
   await p.goto(U+'?b='+s+(mode==='promo'?'&promo=LAIRFF90':'')+'&t='+mode+ch+'#'+(ch==='sum'?'prop':ch));await p.waitForTimeout(900);if(ch==='prop'){await p.keyboard.press('ArrowRight');await p.waitForTimeout(500)} // the summary is the Proposal's step 1
   const t=await p.$eval('#stage',e=>e.innerText);
   if(BADTXT.test(t))fail(s,mode,ch,'bad text:',(t.match(BADTXT)||[])[0],JSON.stringify(t.slice(Math.max(0,t.search(BADTXT)-60),t.search(BADTXT)+40)));
   const ttl=await p.$eval('#stage .ttl',e=>e.innerText).catch(()=>'');if(!ttl.trim()||/–/.test(ttl))fail(s,mode,ch,'empty or dashed headline:',ttl);
   const ov=await p.evaluate(()=>{const o=[];document.querySelectorAll('#stage .card').forEach(c=>{const r=c.getBoundingClientRect();c.querySelectorAll('*').forEach(e=>{const q=e.getBoundingClientRect();if(q.height&&q.bottom>r.bottom+2&&!e.closest('.tblw,.fwrap,.ckx'))o.push((c.className||'').slice(0,30)+' > '+e.tagName+'.'+String(e.className).slice(0,20))})});return o.slice(0,3)});
   if(ov.length)fail(s,mode,ch,'spills out of its card:',ov);
   if(ch==='worth'&&!/Worst case/.test(t))fail(s,mode,'worth: no worst case line');
   if(ch==='worth'&&mode!=='all'&&await p.$('.bev')&&!/Tap the one that fits you|Set your average spend/.test(t))fail(s,mode,'worth: no tap prompt');
   if(ch==='worth'&&mode==='all'&&!(await p.$('.bev.on')))fail(s,mode,'worth: their return visits not selected');
   if(ch==='prop'&&!/Worst case/.test(t))fail(s,mode,'prop: no worst case row');
   if(mode==='promo'&&(ch==='plan'||ch==='prop')){
    if(!/\$3,500/.test(t))fail(s,'promo',ch,'no $3,500');
    if(!/for your first 90 days, then \$5,000\/mo/.test(t))fail(s,'promo',ch,'no "first 90 days, then $5,000" line');
    if(!/refer 3 businesses/.test(t))fail(s,'promo',ch,'no friends and family terms');}
   if(mode==='promo'&&ch==='worth'&&!/to cover \$3,500/.test(t))fail(s,'promo','worth: break-even not at $3,500');
   if(s===slugs[0])await p.screenshot({path:D+'fb-'+mode+'-'+ch+'.png'});
  }
  if(mode==='promo'){await p.goto(U+'?b='+s+'&promo=LAIRFF90#prop');await p.waitForTimeout(900);await p.keyboard.press('ArrowRight');await p.waitForTimeout(500);await p.context().grantPermissions(['clipboard-read','clipboard-write']);
   await p.click('.prshare');await p.waitForTimeout(200);const u=await p.evaluate(()=>navigator.clipboard.readText()).catch(()=>'');if(!/promo=LAIRFF90/.test(u))fail(s,'promo','share link has no code:',u);
   await p.click('[data-ckx="open"]');await p.waitForTimeout(300);const ck=await p.$eval('#ckx',e=>e.innerText);if(!/LAIRFF90 applied/.test(ck)||!/\$3,500/.test(ck))fail(s,'promo','checkout does not show the code');}
  if(errs.length)fail(s,mode,'script errors',errs);await p.close()}
 console.log(s,'checked')}
console.log(bad?bad+' problems':'all good');await b.close();process.exit(bad?1:0)})();
