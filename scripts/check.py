#!/usr/bin/env python3
"""Sanity checks for the built site: one H1, internal links resolve, JSON-LD parses,
no root-absolute internal paths, unique titles, no CNAME file."""
import glob, json, os, re, sys
from urllib.parse import urldefrag
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
errs, titles = [], {}
assert not os.path.exists(os.path.join(ROOT, "CNAME")), "CNAME must not exist yet"
for f in sorted(glob.glob(os.path.join(ROOT, "**", "*.html"), recursive=True)):
    rel = os.path.relpath(f, ROOT); html = open(f).read()
    if len(re.findall(r"<h1[\s>]", html)) != 1: errs.append(f"{rel}: H1 count != 1")
    t = re.search(r"<title>(.*?)</title>", html).group(1)
    if t in titles: errs.append(f"{rel}: duplicate title with {titles[t]}")
    titles[t] = rel
    for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', html, re.S):
        try: json.loads(m.group(1).replace("<\\/", "</"))
        except Exception as ex: errs.append(f"{rel}: bad JSON-LD {ex}")
    ids = set(re.findall(r'\bid="([^"]+)"', html))
    for m in re.finditer(r'\b(?:href|src)="([^"]+)"', html):
        u = m.group(1)
        if u.startswith(("http", "mailto:", "tel:")): continue
        if u.startswith("/"): errs.append(f"{rel}: root-absolute path {u}"); continue
        if rel == "404.html": continue  # uses <base>
        path, frag = urldefrag(u)
        if not path:
            if frag and frag not in ids: errs.append(f"{rel}: missing #{frag}")
            continue
        tgt = os.path.normpath(os.path.join(os.path.dirname(f), path))
        if path.endswith("/") or os.path.isdir(tgt): tgt = os.path.join(tgt, "index.html")
        if not os.path.exists(tgt): errs.append(f"{rel}: broken {u}"); continue
        if frag and f'id="{frag}"' not in open(tgt).read(): errs.append(f"{rel}: missing anchor {u}")
print("\n".join(errs) or f"OK: {len(titles)} pages checked")
sys.exit(1 if errs else 0)
