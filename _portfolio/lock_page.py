#!/usr/bin/env python3
"""Put a report behind the password screen the AMP search-network page uses, or open one.

    python3 _portfolio/lock_page.py lock <plain.html> <locked page to update, e.g. amp-search-network/index.html>
    python3 _portfolio/lock_page.py open <locked page> <plain.html to write>

The password comes from LAIR_PAGE_PW or a prompt, never from a file or the command line. `lock` first checks
that the password opens the page being replaced, so a report is never re-locked under a different password by
mistake, then keeps that page's password screen and swaps in the new content (new salt and IV). Encryption
matches the page's own script: PBKDF2-SHA256 (iterations from the page) -> AES-256-GCM.

Never commit the plain HTML of a locked report: this repository is public.
"""
import base64
import getpass
import os
import re
import sys

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

PAYLOAD = re.compile(r'var D=\{s:"([^"]+)",i:"([^"]+)",c:"([^"]+)",n:(\d+)\};')


def key(pw, salt, n):
    return PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=n).derive(pw.encode())


def read_locked(path):
    page = open(path, encoding="utf-8").read()
    m = PAYLOAD.search(page)
    if not m:
        sys.exit(f"{path} has no locked payload in the expected format.")
    s, i, c, n = m.groups()
    return page, m, base64.b64decode(s), base64.b64decode(i), base64.b64decode(c), int(n)


def password():
    return os.environ.get("LAIR_PAGE_PW") or getpass.getpass("Page password: ")


def open_page(path, pw):
    page, m, salt, iv, ct, n = read_locked(path)
    try:
        return AESGCM(key(pw, salt, n)).decrypt(iv, ct, None), page, m, n
    except Exception:
        sys.exit("That password does not open " + path)


def main():
    if len(sys.argv) != 4 or sys.argv[1] not in ("lock", "open"):
        sys.exit(__doc__)
    cmd, a, b = sys.argv[1:]
    pw = password()
    if cmd == "open":
        plain, *_ = open_page(a, pw)
        open(b, "wb").write(plain)
        print(f"Opened {a} -> {b} ({len(plain):,} bytes). Do not commit {b}.")
        return
    plain = open(a, "rb").read()
    _, page, m, n = open_page(b, pw)  # same password as the page it replaces
    salt, iv = os.urandom(16), os.urandom(12)
    ct = AESGCM(key(pw, salt, n)).encrypt(iv, plain, None)
    enc = lambda x: base64.b64encode(x).decode()
    new = page[:m.start()] + f'var D={{s:"{enc(salt)}",i:"{enc(iv)}",c:"{enc(ct)}",n:{n}}};' + page[m.end():]
    open(b, "w", encoding="utf-8").write(new)
    assert AESGCM(key(pw, salt, n)).decrypt(iv, ct, None) == plain
    print(f"Locked {a} ({len(plain):,} bytes) into {b}; checked it opens with the same password.")


if __name__ == "__main__":
    main()
