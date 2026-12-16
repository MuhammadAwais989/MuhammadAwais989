#!/usr/bin/env python3
"""
preview.py - build a single self-contained preview of the profile page.

    python3 preview.py [dir]   ->  <dir>/preview/index.html

Every SVG is inlined, so the file opens anywhere with the animation running
and nothing is fetched from the network.
"""

import json
import os
import re
import sys


def inline_svg(path, width=None):
    with open(path, encoding="utf-8") as handle:
        svg = handle.read()
    svg = re.sub(r"<\?xml[^>]*\?>", "", svg)
    svg = svg.replace("<svg ", '<svg style="max-width:100%;height:auto" ', 1)
    # ids are global once inlined - namespace them per file
    tag = re.sub(r"[^a-z0-9]", "", os.path.basename(path).lower())
    for name in set(re.findall(r'id="([^"]+)"', svg)):
        svg = svg.replace('id="%s"' % name, 'id="%s_%s"' % (name, tag))
        svg = svg.replace('url(#%s)' % name, 'url(#%s_%s)' % (name, tag))
        svg = svg.replace('clip-path="url(#%s)"' % name, 'clip-path="url(#%s_%s)"' % (name, tag))
    return svg


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else "."
    cfg = json.load(open(os.path.join(root, "profile.json"), encoding="utf-8"))
    readme = open(os.path.join(root, "README.md"), encoding="utf-8").read()

    def swap(match):
        src, width = match.group(1), match.group(2) or "860"
        path = os.path.join(root, src)
        return inline_svg(path, width) if os.path.exists(path) else match.group(0)

    body = re.sub(r'<img src="([^"]+\.svg)"[^>]*?(?:width="(\d+)")?[^>]*>', swap, readme)
    body = re.sub(r"^### (.+)$", r"<h3>\1</h3>", body, flags=re.M)
    body = body.replace("<sub>", '<span class="sub">').replace("</sub>", "</span>")

    initials = "".join(part[0] for part in cfg["name"].split()[:2]).upper()
    html = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>%(name)s - profile preview</title>
<style>
  :root { color-scheme: dark; }
  body { margin:0; background:#0d1117; color:#e6edf3; font:14px/1.5 -apple-system,'Segoe UI',Roboto,sans-serif; }
  .bar { background:#010409; border-bottom:1px solid #30363d; padding:12px 24px; font-size:13px; color:#8b949e; }
  .bar b { color:#e6edf3; }
  .wrap { max-width:1280px; margin:0 auto; padding:24px; display:flex; gap:32px; align-items:flex-start; }
  .side { width:296px; flex:none; }
  .avatar { width:260px; height:260px; border-radius:50%%; background:linear-gradient(135deg,#0b1222,#111c2e);
            border:1px solid #30363d; display:flex; align-items:center; justify-content:center;
            font-size:84px; font-weight:700; color:%(accent)s; letter-spacing:2px; }
  .side h1 { font-size:26px; margin:16px 0 0; }
  .side h2 { font-size:19px; font-weight:400; color:#8b949e; margin:2px 0 14px; }
  .side p { color:#8b949e; font-size:13px; margin:4px 0; }
  .main { flex:1; min-width:0; }
  .card { border:1px solid #30363d; border-radius:6px; }
  .card .head { border-bottom:1px solid #30363d; padding:10px 16px; font-size:13px; color:#8b949e; }
  .card .body { padding:28px 20px; }
  .card .body p { text-align:center; margin:14px 0; }
  .card .body svg { vertical-align:middle; margin:3px; }
  h3 { text-align:center; font-size:17px; margin:26px 0 10px; }
  .sub { color:#8b949e; font-size:12px; }
  .note { max-width:1280px; margin:0 auto; padding:0 24px 40px; color:#8b949e; font-size:12.5px; }
</style></head><body>
<div class="bar">Local preview &mdash; <b>github.com/%(user)s</b> &mdash; nothing has been pushed</div>
<div class="wrap">
  <div class="side">
    <div class="avatar">%(initials)s</div>
    <h1>%(name)s</h1><h2>%(user)s</h2>
    <p>%(roles)s</p><p>%(location)s</p>
  </div>
  <div class="main">
    <div class="card"><div class="head">%(user)s / README.md</div><div class="body">%(body)s</div></div>
  </div>
</div>
<div class="note">This is a copy of your profile page. The panels below your README are the real SVG files,
with your real contribution data. Say what you want changed and they get rebuilt.</div>
</body></html>""" % {
        "name": cfg["name"], "user": cfg["username"], "initials": initials,
        "accent": cfg["accent"], "roles": " &middot; ".join(cfg["roles"]),
        "location": cfg.get("location", ""), "body": body,
    }

    out = os.path.join(root, "preview", "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as handle:
        handle.write(html)
    print("preview written to", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
