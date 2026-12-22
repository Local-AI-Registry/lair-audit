#!/usr/bin/env python3
"""Password-protect a page for real: encrypt it, so the content can't be read from the page source or this public repo.

    LOCK_PASSWORD='the password' python3 _template/lock.py <folder>/index.html [--unlock-key KEY] [--name "Shown name"]

The page is replaced by a small gate (same look and format as /emudhra/): the original HTML is encrypted with AES-GCM
under a key derived from the password (PBKDF2-SHA256, 310,000 rounds). Typing the password decrypts it in the browser.
- The password comes only from the LOCK_PASSWORD environment variable. Never write it into the repo or a commit message.
- Typed passwords are matched ignoring case and surrounding spaces (and, as a second try, all spaces), as the old gates did.
- --unlock-key: the sessionStorage key the page's own old gate sets ('1') once unlocked, so it doesn't ask twice.
- The gate keeps the page's <title>, description and link-preview (og:/twitter:) tags, so shared links still preview.
- A plain gate that only hides the page (a password or hash written in the page) protects nothing: anyone can read the
  source. Use this instead. Remember the old, readable version stays in git history.
Needs: pip install cryptography
"""
import argparse, base64, html, json, os, re, sys

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

ROUNDS = 310000
MARK = "<!-- lair-lock v1 -->"


def encrypt(page: str, password: str) -> dict:
    salt, iv = os.urandom(16), os.urandom(12)
    key = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=ROUNDS).derive(password.encode())
    ct = AESGCM(key).encrypt(iv, page.encode(), None)
    b = lambda x: base64.b64encode(x).decode()
    return {"s": b(salt), "v": b(iv), "i": ROUNDS, "c": b(ct)}


def head_tags(page: str) -> str:
    """The tags a link preview reads, copied from the page's own head."""
    head = page.split("</head>", 1)[0]
    keep = re.findall(r"<title>.*?</title>", head, re.S)[:1]
    for m in re.finditer(r"<meta\b[^>]*>", head):
        t = m.group(0)
        if re.search(r"""(property|name)\s*=\s*["'](og:|twitter:|description)""", t):
            keep.append(t)
    for m in re.finditer(r"""<link\b[^>]*rel\s*=\s*["'](icon|apple-touch-icon|shortcut icon)["'][^>]*>""", head):
        keep.append(m.group(0))
    return "\n".join(keep)


def gate(page: str, password: str, name: str, unlock_key: str) -> str:
    P = json.dumps(encrypt(page, password))
    sk = "lair-lock:" + re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    uk = json.dumps(unlock_key or "")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
{MARK}
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow">
{head_tags(page)}
<style>
:root{{color-scheme:light dark;--ink:#0B1A2E;--bg:#F6F4EF;--card:#fff;--line:#E3E6EC;--soft:#5a6474;--blue:#1F4FE0;--coral:#C2361A}}
@media (prefers-color-scheme:dark){{:root{{--ink:#EEF1F6;--bg:#0B1220;--card:#131C2E;--line:#25304A;--soft:#9AA6BA;--blue:#7C9BFF;--coral:#FF8A70}}}}
*{{box-sizing:border-box}}
body{{margin:0;min-height:100vh;display:grid;place-items:center;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif;padding:24px}}
.g{{width:100%;max-width:380px;background:var(--card);border:1px solid var(--line);border-radius:20px;padding:32px 28px;box-shadow:0 10px 30px rgba(11,26,46,.08)}}
.lg{{display:flex;align-items:center;gap:10px;font-weight:700;font-size:17px}}
.lg svg{{width:22px;height:22px}}
h1{{font-size:22px;line-height:1.25;margin:22px 0 6px}}
p{{margin:0 0 20px;color:var(--soft);font-size:14.5px}}
label{{display:block;font-size:13px;font-weight:600;margin-bottom:6px}}
input{{width:100%;font:inherit;padding:12px 14px;border-radius:12px;border:1.5px solid var(--line);background:transparent;color:var(--ink)}}
input:focus{{outline:none;border-color:var(--blue)}}
button{{width:100%;margin-top:14px;font:600 16px/1 inherit;font-family:inherit;padding:14px;border:0;border-radius:12px;background:var(--blue);color:#fff;cursor:pointer}}
button:disabled{{opacity:.6;cursor:wait}}
.err{{color:var(--coral);font-size:14px;min-height:20px;margin:10px 0 0}}
</style>
</head>
<body>
<form class="g" id="f" autocomplete="off">
  <div class="lg"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2 22 21h-6.2L12 13.6 8.2 21H2z" fill="#1F4FE0"/><path d="M12 2l2.7 5.1H9.3z" fill="#FF5A3C"/></svg>Local AI Registry</div>
  <h1>{html.escape(name)}</h1>
  <p>This page is private. Enter the password you were given.</p>
  <label for="pw">Password</label>
  <input id="pw" type="password" required autofocus autocapitalize="off" autocorrect="off" spellcheck="false">
  <button id="go" type="submit">Open</button>
  <p class="err" id="err" role="alert"></p>
</form>
<script>
(function(){{
var P={P},SK={json.dumps(sk)},UK={uk};
function u8(s){{return Uint8Array.from(atob(s),function(c){{return c.charCodeAt(0)}})}}
async function open1(pw){{
  var k=await crypto.subtle.importKey('raw',new TextEncoder().encode(pw),'PBKDF2',false,['deriveKey']);
  var key=await crypto.subtle.deriveKey({{name:'PBKDF2',salt:u8(P.s),iterations:P.i,hash:'SHA-256'}},k,{{name:'AES-GCM',length:256}},false,['decrypt']);
  return new TextDecoder().decode(await crypto.subtle.decrypt({{name:'AES-GCM',iv:u8(P.v)}},key,u8(P.c)));
}}
async function open(raw){{
  var a=String(raw).trim().toLowerCase(),b=String(raw).replace(/\\s+/g,'').toLowerCase();
  try{{return [await open1(a),a]}}catch(e){{if(b===a)throw e;return [await open1(b),b]}}
}}
function show(r){{try{{sessionStorage.setItem(SK,r[1]);if(UK)sessionStorage.setItem(UK,'1')}}catch(e){{}}document.open();document.write(r[0]);document.close()}}
var f=document.getElementById('f'),pw=document.getElementById('pw'),go=document.getElementById('go'),err=document.getElementById('err');
try{{var saved=sessionStorage.getItem(SK);if(saved){{open(saved).then(show).catch(function(){{sessionStorage.removeItem(SK)}})}}}}catch(e){{}}
f.addEventListener('submit',function(e){{e.preventDefault();err.textContent='';go.disabled=true;go.textContent='Opening\\u2026';
  open(pw.value).then(show).catch(function(){{go.disabled=false;go.textContent='Open';err.textContent='That password didn\\u2019t work. Try again.';pw.select()}})}});
}})();
</script>
</body>
</html>
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("page")
    ap.add_argument("--unlock-key", default="")
    ap.add_argument("--name", default="")
    a = ap.parse_args()
    pw = os.environ.get("LOCK_PASSWORD", "")
    if not pw:
        sys.exit("Set LOCK_PASSWORD (never put the password in the repo).")
    page = open(a.page, encoding="utf-8").read()
    if MARK in page:
        sys.exit(a.page + " is already locked.")
    name = a.name or html.unescape(re.sub(r"\s+", " ", (re.findall(r"<title>(.*?)</title>", page, re.S) or ["Private page"])[0]).strip())
    open(a.page, "w", encoding="utf-8").write(gate(page, pw.strip().lower(), name, a.unlock_key))
    print("locked", a.page)


if __name__ == "__main__":
    main()
