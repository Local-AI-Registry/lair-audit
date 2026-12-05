// The 1200x630 preview image for a share link: node card.js <out.png> <name> <city> <fonts dir> <logo svg> [<service> <rating> <reviews>]
// Service puts the practice's own question in the bubble ("Who's the best dermatologist in Scottsdale?"); rating and reviews add
// their Google stars under the name. All three come from the saved audit and are left out when missing.
// Also writes <out>.jpg beside it (about 100KB; WhatsApp skips previews over 300KB), which the og:image tags use.
// Navy, like the story's cover: the business name as the headline, and a phone-style AI answer with a "Is it you?" row.
// An empty <name> draws the generic card used by /ai-audit/ itself (../og.png).
const {chromium}=require('playwright');const fs=require('fs'),path=require('path');
const [out,name,city,fonts,,svc0,rat0,rev0]=process.argv.slice(2);
const svc=String(svc0||'').trim().toLowerCase(),rat=parseFloat(rat0),rev=parseInt(rev0,10),stars=name&&rat>0&&rev>0;
const f=(d,n)=>'data:font/woff2;base64,'+fs.readFileSync(path.join(d,n)).toString('base64');
const NS=path.join(__dirname,'..','..','assets');
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'})[c]);
const town=city?esc(city.split(',')[0]):'';
const size=!name?68:name.length>40?52:name.length>28?60:name.length>18?70:80;
const head=name?esc(name):'When customers ask AI, <i>does it name you?</i>';
const sub=name?'<i>What AI tells people searching'+(town?' in '+town:' nearby')+'</i>':'';
const ask='Who\'s the best'+(svc?' '+esc(svc):'')+(town?' in '+town:' near me')+'?';
const rate=stars?'<div class="r"><span>★</span>'+rat.toFixed(1)+' on Google · '+rev.toLocaleString('en-US')+' reviews</div>':'';
const MARK='<svg viewBox="0 0 100 100"><path d="M50 10 L92 86 L64 86 L50 58 L36 86 L8 86 Z" fill="#6b8fff"/><path d="M50 10 L61 30 L39 30 Z" fill="#FF5A3C"/></svg>';
const html=`<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:H;font-weight:100 900;src:url(${f(fonts,'hanken.woff2')})}
@font-face{font-family:B;font-weight:200 800;src:url(${f(fonts,'bricolage.woff2')})}
@font-face{font-family:N;font-weight:400 700;src:url(${f(NS,'newsreader.woff2')})}
@font-face{font-family:N;font-style:italic;font-weight:400 700;src:url(${f(NS,'newsreader-italic.woff2')})}
*{box-sizing:border-box;margin:0}
body{width:1200px;height:630px;overflow:hidden;font-family:H,Arial,sans-serif;color:#fff;position:relative;
 background:radial-gradient(120% 95% at 88% 8%,#2348a0 0%,#13285a 38%,#0B1A2E 70%)}
.dots{position:absolute;inset:0;background-image:radial-gradient(rgba(255,255,255,.2) 1px,transparent 1.5px);background-size:28px 28px;
 -webkit-mask-image:radial-gradient(60% 80% at 82% 40%,#000 0%,transparent 75%)}
.glow{position:absolute;width:620px;height:620px;right:-90px;top:10px;border-radius:50%;background:radial-gradient(#3d6cf0 0%,transparent 65%);opacity:.4}
.ring{position:absolute;border-radius:50%;border:1.5px solid rgba(143,176,255,.18);right:-110px;top:-60px;width:760px;height:760px}
.ring.r2{right:30px;top:80px;width:480px;height:480px}
.l{position:absolute;left:72px;top:62px;bottom:62px;width:610px;display:flex;flex-direction:column}
.brand{display:flex;align-items:center;gap:12px;font:700 26px/1 B,sans-serif;letter-spacing:-.01em}
.brand svg{width:36px;height:36px}
.mid{margin:auto 0}
.k{font-size:17px;font-weight:700;letter-spacing:.16em;text-transform:uppercase;color:#8fb0ff}
h1{margin-top:16px;font-family:N,Georgia,serif;font-weight:500;font-size:${size}px;line-height:1.04;letter-spacing:-.015em;text-wrap:balance}
h1 i,.s i{color:#b9cbff;font-weight:400}
.s{margin-top:14px;font-family:N,Georgia,serif;font-size:34px;line-height:1.15;text-wrap:balance}
.r{margin-top:18px;display:flex;align-items:center;gap:10px;font-size:20px;font-weight:600;color:#dfe6ff}.r span{color:#FFC94D;letter-spacing:2px;font-size:22px}.r em{font-style:normal;color:rgba(255,255,255,.25)}
.ai{display:flex;gap:10px}
.ai span{font-size:17px;font-weight:600;padding:9px 16px;border-radius:99px;background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.2)}
.card{position:absolute;right:72px;top:96px;width:400px;background:#fff;color:#0B1A2E;border-radius:28px;padding:26px 24px 24px;
 box-shadow:0 40px 80px rgba(0,0,0,.45),0 0 0 8px rgba(255,255,255,.08);transform:rotate(2.5deg)}
.q{margin-left:auto;width:max-content;max-width:100%;background:#1F4FE0;color:#fff;font-size:21px;font-weight:600;padding:12px 18px;border-radius:20px 20px 6px 20px}
.lab{margin:22px 0 4px;font-size:13px;font-weight:700;letter-spacing:.14em;color:#6b7690}
.row{display:flex;align-items:center;gap:12px;padding:13px 14px;border-radius:14px;background:#F2F4F8;margin-top:9px;font-size:19px;font-weight:700}
.row b{flex:none;width:30px;height:30px;border-radius:50%;background:#0B1A2E;color:#fff;display:grid;place-items:center;font-size:15px}
.bar{height:11px;border-radius:6px;background:#C9D0DD}
.row.you{background:#FFF1EE;border:2px dashed #FF5A3C;color:#C8321B}
.row.you b{background:#FF5A3C}
</style></head><body><div class="glow"></div><div class="ring"></div><div class="ring r2"></div><div class="dots"></div>
<div class="l"><div class="brand">${MARK}Local AI Registry</div>
<div class="mid"><div class="k">AI Visibility Audit</div><h1>${head}</h1>${sub?'<div class="s">'+sub+'</div>':''}${rate}</div>
<div class="ai"><span>ChatGPT</span><span>Gemini</span><span>Perplexity</span><span>Claude</span></div></div>
<div class="card"><div class="q">${ask}</div><div class="lab">AI NAMED</div>
<div class="row"><b>1</b><div class="bar" style="width:72%"></div></div>
<div class="row"><b>2</b><div class="bar" style="width:56%"></div></div>
<div class="row"><b>3</b><div class="bar" style="width:64%"></div></div>
<div class="row you"><b>?</b>Is it you?</div></div>
</body></html>`;
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1200,height:630},deviceScaleFactor:1});
await p.setContent(html);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(200);await p.screenshot({path:out});if(/\.png$/.test(out))await p.screenshot({path:out.replace(/\.png$/,".jpg"),type:"jpeg",quality:88});await b.close()})();
