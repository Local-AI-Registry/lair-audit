// Back and Next keep one size and place on every step, so Back is never under the pointer when Next's label changes.
// Run from _build: bash tests/serve.sh node tests/navfixed.js
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();let bad=0;
for(const [w,h] of [[1440,810],[1920,1080],[1100,700]]){const p=await b.newPage({viewport:{width:w,height:h}});
 await p.goto('http://localhost:9314/ai-audit/?b=illume-med-spa#how');await p.waitForTimeout(1500);const seen=new Set();
 for(let i=0;i<40;i++){const r=await p.evaluate(()=>{const n=document.querySelector('.top [data-nav="next"]'),k=document.querySelector('.top [data-nav="prev"]');if(!n||!k)return null;
   const a=n.getBoundingClientRect(),c=k.getBoundingClientRect(),t=n.textContent.trim();return {x:Math.round(c.left)+','+Math.round(c.width)+','+Math.round(a.left)+','+Math.round(a.width),t,clip:n.scrollWidth>n.clientWidth+1}});
  if(r){seen.add(r.x);if(r.clip){bad++;console.log('FAIL',w,'Next label clipped:',r.t)}}
  if(await p.evaluate(()=>{const n=document.querySelector('.top [data-nav="next"]');return !n||n.disabled}))break;await p.keyboard.press('ArrowRight');await p.waitForTimeout(250)}
 if(seen.size!==1){bad++;console.log('FAIL',w,'Back/Next moved:',[...seen].join(' | '))}await p.close()}
await b.close();console.log(bad?bad+' problems':'navfixed: all good')})();
