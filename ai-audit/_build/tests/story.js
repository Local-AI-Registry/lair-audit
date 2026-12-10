// The story (one scrolling page), for every demo business, three ways (no answers, all answers, a friends-and-family code)
// on a laptop, a tablet and a phone (lair-api mocked). Checks: no script errors; no NaN, undefined, null, $0 or a lone dash
// where a number should be; no sideways scrolling; a real headline; the chapters are there; old chapter links (#plan,
// #worth, #score, #prop) open the story; Get started opens checkout.
// Run from _build: tests/serve.sh node tests/story.js [<slug> ...]   (no slugs = every demo business)
const {chromium,devices}=require('playwright');const fs=require('fs');(async()=>{const b=await chromium.launch();
const slugs=process.argv.slice(2).length?process.argv.slice(2):fs.readdirSync(__dirname+'/../../sets').map(f=>f.replace(/\.json$/,''));
const U='http://localhost:9314/ai-audit-story/',D=__dirname+'/shots/';let bad=0;const fail=(...a)=>{bad++;console.log('FAIL',...a)};
const ALL={role:'The owner',rival:'',agency:'Yes, they just started',grow:['Botox'],spend:400,visits:2.5,margin:40,newpm:20,cap:5,source:'Google',mspend:2000,goal:'Beat a competitor'};
const FF={valid:true,code:'LAIRFF90',label:'$1,500 off for 3 months',name:'Friends and family',amount_off:150000,percent_off:null,duration:'repeating',duration_in_months:3,program:'ff',redeem_by:null};
const BADTXT=/NaN|undefined|\bnull\b|\$0(?![\d,.])|(^|\s)[–-](\s|$)/m;
const SIZES=[['laptop',{viewport:{width:1440,height:810}}],['tablet',{viewport:{width:820,height:1180},hasTouch:true,isMobile:true}],['phone',devices['iPhone 13']]];
for(const s of slugs){
 for(const [sz,opt] of SIZES)for(const mode of ['none','all','promo']){
  if(sz!=='laptop'&&mode!=='all')continue; // modes change the numbers, sizes change the layout: all modes on laptop, all sizes with answers
  const c=await b.newContext(Object.assign({},opt,{deviceScaleFactor:1}));const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
  await p.route('**/billing/promo',r=>r.fulfill({status:200,contentType:'application/json',headers:{'Access-Control-Allow-Origin':'*'},body:JSON.stringify(FF)}));
  await p.goto(U+'?b='+s+'#find');await p.waitForTimeout(500);
  await p.evaluate(([k,m,A])=>{localStorage.removeItem('lair-ans:b:'+k);localStorage.removeItem('lair-promo:b:'+k);if(m==='all')localStorage.setItem('lair-ans:b:'+k,JSON.stringify(A))},[s,mode,ALL]);
  await p.goto(U+'?b='+s+(mode==='promo'?'&promo=LAIRFF90':'')+'&t='+sz+mode+'#story');await p.waitForTimeout(1300);
  const tag=[s,sz,mode];
  const r=await p.evaluate(()=>{const st=document.querySelector('.story'),t=st?st.innerText:'';const W=innerWidth,wide=[];
   document.querySelectorAll('.story *').forEach(e=>{const q=e.getBoundingClientRect();if(q.width&&(q.right>W+1||q.left<-1)&&!e.closest('.stnl,[data-deco],.stswp'))wide.push(e.tagName+'.'+String(e.className).slice(0,24))});
   return {has:!!st,t,h1:(document.querySelector('.stcov h1')||{}).textContent||'',ids:[...document.querySelectorAll('.story [id]')].map(e=>e.id),side:document.documentElement.scrollWidth>W+1,wide:wide.slice(0,4),hash:location.hash}});
  if(!r.has){fail(...tag,'no story on #story:',r.hash);await c.close();continue}
  const m=r.t.match(BADTXT);if(m)fail(...tag,'bad text:',JSON.stringify(r.t.slice(Math.max(0,m.index-70),m.index+40)));
  if(r.h1.trim().length<20||/–|—/.test(r.h1))fail(...tag,'weak or dashed headline:',r.h1);
  for(const id of ['st-top','st-sum','st-answer','st-asked','st-hold','st-blue','st-prize','st-cost','st-plan'])if(!r.ids.includes(id))fail(...tag,'missing section',id);
  if(r.side)fail(...tag,'page scrolls sideways');if(r.wide.length)fail(...tag,'wider than the screen:',r.wide);
  if(mode==='promo'&&!/\$3,500/.test(r.t))fail(...tag,'promo price not shown');
  if(mode==='all'&&sz==='laptop'){
   for(const h of ['plan','worth','score','prop']){await p.evaluate(x=>{location.hash=x},h);await p.waitForTimeout(500);
    const ok=await p.evaluate(()=>!!document.querySelector('.story'));if(!ok)fail(...tag,'#'+h+' did not open the story')}
   await p.click('.stcta');await p.waitForTimeout(400);if(await p.$eval('#ckx',e=>e.hidden).catch(()=>true))fail(...tag,'Get started did not open checkout')}
  if(s===slugs[0]&&mode!=='promo')await p.screenshot({path:D+'story-'+sz+'-'+mode+'.png',fullPage:true});
  if(errs.length)fail(...tag,'errors',errs.slice(0,3));
  await c.close()}
 console.log(s,'checked')}
console.log(bad?bad+' problems':'all good');await b.close();process.exit(bad?1:0)})();
