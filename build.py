#!/usr/bin/env python3
"""
build.py - render every animated asset for the GitHub profile README.

    python3 build.py [profile.json] [output-dir]

Reads profile.json (your settings) and data/stats.json (your GitHub numbers)
and writes assets/*.svg plus README.md. Python standard library only.
"""

import datetime
import json
import math
import os
import sys

SANS = "'Segoe UI',Roboto,-apple-system,Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'JetBrains Mono',Menlo,Consolas,monospace"

INK = "#E6EDF3"
DIM = "#8FA3B8"
FAINT = "#56687C"
PANEL_W = 860


# ----------------------------------------------------------------- helpers

def esc(text):
    return (str(text).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;").replace('"', "&quot;"))


def hex_to_rgb(value):
    value = value.lstrip("#")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))


def mix(color_a, color_b, t):
    a, b = hex_to_rgb(color_a), hex_to_rgb(color_b)
    return "#%02x%02x%02x" % tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def shade(color, factor):
    r, g, b = hex_to_rgb(color)
    return "#%02x%02x%02x" % (min(255, round(r * factor)),
                              min(255, round(g * factor)),
                              min(255, round(b * factor)))


def svg_open(width, height):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" '
            f'xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
            f'role="img" font-family="{SANS}">')


def base_defs(accent, accent2, uid=""):
    """Shared gradients. Dark on purpose, so panels look identical in
    GitHub's light and dark themes."""
    return f'''<defs>
<linearGradient id="bg{uid}" x1="0" y1="0" x2="1" y2="1">
  <stop offset="0" stop-color="#080C16"/>
  <stop offset="0.5" stop-color="#0B1222"/>
  <stop offset="1" stop-color="#060910"/>
</linearGradient>
<linearGradient id="hair{uid}" x1="0" y1="0" x2="1" y2="0">
  <stop offset="0" stop-color="{accent}" stop-opacity="0"/>
  <stop offset="0.5" stop-color="{accent}" stop-opacity="0.55"/>
  <stop offset="1" stop-color="{accent2}" stop-opacity="0"/>
</linearGradient>
<linearGradient id="sheen{uid}" x1="0" y1="0" x2="1" y2="0">
  <stop offset="0" stop-color="#ffffff" stop-opacity="0"/>
  <stop offset="0.5" stop-color="#ffffff" stop-opacity="0.10"/>
  <stop offset="1" stop-color="#ffffff" stop-opacity="0"/>
</linearGradient>
</defs>'''


def shell(width, height, accent, radius=16, uid=""):
    """Panel background: gradient card, hairline border, lit top edge."""
    return (
        f'<rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="{radius}" '
        f'fill="url(#bg{uid})" stroke="{accent}" stroke-opacity="0.18"/>'
        f'<rect x="{radius}" y="1" width="{width - radius * 2}" height="1.5" fill="url(#hair{uid})"/>'
    )


def grid_lines(width, height, step=42, opacity=0.045):
    out = []
    x = step
    while x < width:
        out.append(f'<line x1="{x}" y1="1" x2="{x}" y2="{height - 1}" '
                   f'stroke="#9BB4CC" stroke-opacity="{opacity}"/>')
        x += step
    y = step
    while y < height:
        out.append(f'<line x1="1" y1="{y}" x2="{width - 1}" y2="{y}" '
                   f'stroke="#9BB4CC" stroke-opacity="{opacity}"/>')
        y += step
    return "".join(out)


def write(path, content):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(content)
    return path


# ------------------------------------------------------------------ panels

def build_hero(cfg, out_dir):
    accent, accent2 = cfg["accent"], cfg["accent2"]
    w, h = PANEL_W, 212
    name = esc(cfg["name"].upper())
    roles = esc("  ·  ".join(cfg["roles"]))
    term = esc(cfg.get("terminal", ""))
    term_w = min(470, 14 + len(term) * 7.6)

    orbit = []
    for radius, dur, size, colour, direction in ((62, 14, 3.4, accent, 1),
                                                 (44, 9, 2.6, accent2, -1),
                                                 (78, 20, 2.2, accent, -1)):
        start, end = (0, 360 * direction)
        orbit.append(
            f'<g transform="translate(726,106)">'
            f'<circle cx="0" cy="0" r="{radius}" fill="none" stroke="{colour}" '
            f'stroke-opacity="0.14" stroke-dasharray="3 7"/>'
            f'<g><animateTransform attributeName="transform" type="rotate" '
            f'from="{start}" to="{end}" dur="{dur}s" repeatCount="indefinite"/>'
            f'<circle cx="{radius}" cy="0" r="{size}" fill="{colour}" fill-opacity="0.9"/>'
            f'</g></g>')

    svg = f'''{svg_open(w, h)}
{base_defs(accent, accent2)}
<defs>
  <linearGradient id="shine" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="{INK}"/>
    <stop offset="0.42" stop-color="{INK}"/>
    <stop offset="0.5" stop-color="{accent}"/>
    <stop offset="0.58" stop-color="{INK}"/>
    <stop offset="1" stop-color="{INK}"/>
    <animateTransform attributeName="gradientTransform" type="translate"
      values="-1 0;1 0;-1 0" dur="7s" repeatCount="indefinite"/>
  </linearGradient>
  <clipPath id="typeclip">
    <rect x="0" y="0" width="{term_w}" height="60">
      <animate attributeName="width" values="0;{term_w};{term_w}"
        keyTimes="0;0.62;1" dur="6s" repeatCount="indefinite"/>
    </rect>
  </clipPath>
  <radialGradient id="glow" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0" stop-color="{accent}" stop-opacity="0.20"/>
    <stop offset="1" stop-color="{accent}" stop-opacity="0"/>
  </radialGradient>
</defs>
{shell(w, h, accent)}
{grid_lines(w, h)}
<ellipse cx="726" cy="106" rx="150" ry="110" fill="url(#glow)"/>
{''.join(orbit)}
<text x="48" y="60" font-family="{MONO}" font-size="12.5" fill="{accent}" letter-spacing="2.6">
  &lt;/&gt; HELLO, WORLD
</text>
<text x="46" y="108" font-size="42" font-weight="700" letter-spacing="1.6" fill="url(#shine)">{name}</text>
<text x="48" y="136" font-size="14.5" fill="{DIM}" letter-spacing="0.4">{roles}</text>
<g transform="translate(48,156)">
  <rect x="0" y="0" width="{term_w + 26}" height="40" rx="9" fill="#05080F"
        stroke="{accent}" stroke-opacity="0.22"/>
  <circle cx="16" cy="20" r="3" fill="#F87171" fill-opacity="0.75"/>
  <circle cx="28" cy="20" r="3" fill="#FBBF24" fill-opacity="0.75"/>
  <circle cx="40" cy="20" r="3" fill="{accent}" fill-opacity="0.85"/>
  <g clip-path="url(#typeclip)" transform="translate(56,0)">
    <text x="0" y="25" font-family="{MONO}" font-size="12.5" fill="{accent}">{term}</text>
  </g>
  <rect x="{56 + term_w - 4}" y="12" width="7" height="16" fill="{accent}" fill-opacity="0.8">
    <animate attributeName="fill-opacity" values="0.85;0;0.85" dur="1.1s" repeatCount="indefinite"/>
  </rect>
</g>
<g transform="translate({w - 150},{h - 26})" opacity="0.8">
  <text x="0" y="0" text-anchor="end" font-family="{MONO}" font-size="11" fill="{FAINT}">
    {esc(cfg.get('location', ''))}
  </text>
</g>
</svg>'''
    return write(os.path.join(out_dir, "assets", "hero.svg"), svg)


def build_about(cfg, out_dir):
    """Longer about panel: prose, a row of facts, and a headline that cycles."""
    accent, accent2 = cfg["accent"], cfg["accent2"]
    heads = cfg["headlines"]
    facts = cfg.get("facts", [])

    body, y = [], 88
    for index, paragraph in enumerate(cfg["about"]):
        if index:
            y += 9
        for line in wrap(paragraph, 108):
            body.append('<text x="48" y="%d" font-size="14.5" fill="#C3D1E0">%s</text>'
                        % (y, esc(line)))
            y += 25

    y += 8
    rule_y = y
    chips, x = [], 48.0
    for fact in facts:
        chip_w = 20 + len(fact) * 6.9
        if x + chip_w > PANEL_W - 40:
            break
        chips.append('<g transform="translate(%.1f,%d)">'
                     '<rect width="%.1f" height="24" rx="12" fill="#0E1626" '
                     'stroke="%s" stroke-opacity="0.22"/>'
                     '<text x="%.1f" y="16" text-anchor="middle" font-family="%s" font-size="10.8" '
                     'fill="%s">%s</text></g>'
                     % (x, rule_y + 20, chip_w, accent2, chip_w / 2, MONO, accent2, esc(fact)))
        x += chip_w + 8
    head_y = rule_y + 76
    h = head_y + 28

    cycle = max(12, 4 * len(heads))
    rotating = []
    for index, phrase in enumerate(heads):
        slot = 1.0 / len(heads)
        start = index * slot
        times = [0, start, start + 0.04, start + slot - 0.04, start + slot, 1]
        values = [0, 0, 1, 1, 0, 0]
        if index == 0:
            times = [0, slot - 0.04, slot, 1 - 0.04, 1]
            values = [1, 1, 0, 0, 1]
        rotating.append(
            '<text x="66" y="%d" font-size="15.5" font-weight="600" fill="%s" opacity="%d">'
            '<animate attributeName="opacity" values="%s" keyTimes="%s" dur="%ds" '
            'repeatCount="indefinite"/>%s</text>'
            % (head_y, accent, 1 if index == 0 else 0,
               ";".join(str(v) for v in values), ";".join("%.4f" % t for t in times),
               cycle, esc(phrase)))

    svg = """%s
%s
%s
<rect x="26" y="26" width="3.5" height="%d" rx="2" fill="%s" fill-opacity="0.75"/>
<text x="48" y="56" font-family="%s" font-size="12" fill="%s" letter-spacing="2.4">// ABOUT</text>
%s
<line x1="48" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-opacity="0.16"/>
%s
<text x="48" y="%d" font-size="15.5" font-weight="700" fill="%s">▸</text>
%s
</svg>""" % (svg_open(PANEL_W, h), base_defs(accent, accent2), shell(PANEL_W, h, accent),
             h - 52, accent, MONO, accent, "".join(body), rule_y, PANEL_W - 26, rule_y, accent,
             "".join(chips), head_y, accent2, "".join(rotating))
    return write(os.path.join(out_dir, "assets", "about.svg"), svg)


ICONS = {
    "globe": '<circle cx="0" cy="0" r="8" fill="none" stroke="{c}" stroke-width="1.6"/>'
             '<ellipse cx="0" cy="0" rx="3.4" ry="8" fill="none" stroke="{c}" stroke-width="1.4"/>'
             '<line x1="-8" y1="0" x2="8" y2="0" stroke="{c}" stroke-width="1.4"/>',
    "github": '<path transform="translate(-9,-9) scale(0.75)" fill="{c}" d="M12 .5A12 12 0 0 0 8.2 23.9c.6.1.8-.3.8-.6v-2c-3.3.7-4-1.6-4-1.6-.6-1.4-1.4-1.8-1.4-1.8-1.1-.7.1-.7.1-.7 1.2.1 1.9 1.2 1.9 1.2 1.1 1.9 2.9 1.3 3.6 1 .1-.8.4-1.3.8-1.6-2.7-.3-5.5-1.3-5.5-5.9 0-1.3.5-2.4 1.2-3.2-.1-.3-.5-1.5.1-3.2 0 0 1-.3 3.3 1.2a11.4 11.4 0 0 1 6 0C17.3 4.6 18.3 5 18.3 5c.6 1.7.2 2.9.1 3.2.8.8 1.2 1.9 1.2 3.2 0 4.6-2.8 5.6-5.5 5.9.4.4.8 1.1.8 2.2v3.3c0 .3.2.7.8.6A12 12 0 0 0 12 .5z"/>',
    "mail": '<rect x="-9" y="-6.5" width="18" height="13" rx="2.5" fill="none" stroke="{c}" stroke-width="1.6"/>'
            '<path d="M-9 -5 L0 2 L9 -5" fill="none" stroke="{c}" stroke-width="1.6"/>',
    "linkedin": '<rect x="-9" y="-9" width="18" height="18" rx="3" fill="none" stroke="{c}" stroke-width="1.6"/>'
                '<rect x="-6" y="-2" width="2.6" height="8" fill="{c}"/><circle cx="-4.7" cy="-5" r="1.5" fill="{c}"/>'
                '<path d="M0 6 V-2 h2.4 v1 a3 3 0 0 1 5 2.2 V6" fill="none" stroke="{c}" stroke-width="1.6"/>',
    "link": '<path d="M-3 3 L3 -3" stroke="{c}" stroke-width="1.8"/>'
            '<path d="M-2 -6 a4 4 0 0 1 6 6" fill="none" stroke="{c}" stroke-width="1.8"/>'
            '<path d="M2 6 a4 4 0 0 1 -6 -6" fill="none" stroke="{c}" stroke-width="1.8"/>',
}


def build_links(cfg, out_dir):
    accent, accent2 = cfg["accent"], cfg["accent2"]
    paths = []
    for index, link in enumerate(cfg["links"]):
        label = esc(link["label"])
        w, h = max(168, 62 + len(label) * 9), 46
        icon = ICONS.get(link.get("icon", "link"), ICONS["link"]).format(c=accent)
        slug = link["label"].lower().replace(" ", "-")
        svg = f'''{svg_open(w, h)}
{base_defs(accent, accent2)}
<defs><clipPath id="pill"><rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="{h // 2}"/></clipPath></defs>
<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="{h // 2}" fill="url(#bg)"
      stroke="{accent}" stroke-opacity="0.28"/>
<g clip-path="url(#pill)">
  <rect x="-90" y="0" width="90" height="{h}" fill="url(#sheen)">
    <animate attributeName="x" values="{-90};{w};{w}" keyTimes="0;0.45;1"
      dur="4.5s" begin="{index * 0.5}s" repeatCount="indefinite"/>
  </rect>
</g>
<g transform="translate(26,{h / 2})">{icon}</g>
<text x="46" y="{h / 2 + 5}" font-size="14" font-weight="600" fill="{INK}">{label}</text>
</svg>'''
        paths.append(write(os.path.join(out_dir, "assets", f"link-{slug}.svg"), svg))
    return paths


def wrap(text, limit):
    words, lines, row = text.split(), [], ""
    for word in words:
        if len(row) + len(word) + 1 > limit:
            lines.append(row)
            row = word
        else:
            row = f"{row} {word}".strip()
    if row:
        lines.append(row)
    return lines


LANG_COLOUR = {"JavaScript": "#F1E05A", "TypeScript": "#3178C6", "HTML": "#E34C26",
               "CSS": "#563D7C", "Dart": "#00B4AB", "Python": "#3572A5"}


def build_projects(cfg, out_dir):
    """One wide card per project: name, one-line summary, stack chips, live links."""
    accent, accent2 = cfg["accent"], cfg["accent2"]
    w, h = PANEL_W, 146
    paths = []
    for index, project in enumerate(cfg["projects"]):
        desc = wrap(project.get("desc", ""), 104)[0] if project.get("desc") else ""

        chips, x = [], 26.0
        for tech in project.get("tech", []):
            chip_w = 17 + len(tech) * 6.6
            if x + chip_w > 606:
                break
            chips.append('<g transform="translate(%.1f,100)">'
                         '<rect width="%.1f" height="23" rx="11.5" fill="#0E1626" '
                         'stroke="%s" stroke-opacity="0.20"/>'
                         '<text x="%.1f" y="15.4" text-anchor="middle" font-size="11" '
                         'fill="#B6C6D6">%s</text></g>'
                         % (x, chip_w, accent2, chip_w / 2, esc(tech)))
            x += chip_w + 7

        buttons, bx = [], float(w - 26)
        for order, link in enumerate(reversed(project.get("links", []))):
            label = link["label"]
            btn_w = 34 + len(label) * 7.4
            bx -= btn_w
            colour = accent if order == len(project.get("links", [])) - 1 else accent2
            buttons.append('<g transform="translate(%.1f,96)">'
                           '<rect width="%.1f" height="30" rx="15" fill="%s" fill-opacity="0.12" '
                           'stroke="%s" stroke-opacity="0.40"/>'
                           '<text x="%.1f" y="19.6" text-anchor="middle" font-family="%s" '
                           'font-size="11.5" fill="%s">%s ↗</text></g>'
                           % (bx, btn_w, colour, colour, btn_w / 2, MONO, colour, esc(label)))
            bx -= 10

        svg = """%s
%s
<defs>
  <clipPath id="card"><rect x="0.5" y="0.5" width="%d" height="%d" rx="14"/></clipPath>
  <linearGradient id="runner" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="%s" stop-opacity="0"/>
    <stop offset="0.5" stop-color="%s" stop-opacity="1"/>
    <stop offset="1" stop-color="%s" stop-opacity="0"/>
  </linearGradient>
</defs>
%s
<g clip-path="url(#card)">
  <rect x="0" y="0" width="%d" height="2" fill="%s" fill-opacity="0.16"/>
  <rect x="-200" y="0" width="200" height="2.4" fill="url(#runner)">
    <animate attributeName="x" values="-200;%d;%d" keyTimes="0;0.6;1" dur="4.4s"
      begin="%.2fs" repeatCount="indefinite"/>
  </rect>
</g>
<text x="26" y="36" font-family="%s" font-size="11" fill="%s" fill-opacity="0.8"
  letter-spacing="1.8">/ PROJECT %02d</text>
<text x="26" y="64" font-size="19" font-weight="700" fill="%s">%s</text>
<text x="26" y="87" font-size="13" fill="%s">%s</text>
%s
%s
</svg>""" % (svg_open(w, h), base_defs(accent, accent2), w - 1, h - 1, accent, accent, accent,
             shell(w, h, accent, radius=14), w, accent, w, w, index * 0.6, MONO, accent,
             index + 1, INK, esc(project["name"]), DIM, esc(desc),
             "".join(chips), "".join(buttons))
        paths.append(write(os.path.join(out_dir, "assets", "project-%d.svg" % (index + 1)), svg))
    return paths


def build_tools(cfg, out_dir):
    accent, accent2 = cfg["accent"], cfg["accent2"]
    groups = cfg["tools"]
    row_h, chip_h, pad_x = 44, 26, 150
    w = PANEL_W
    h = 72 + row_h * len(groups)

    body, counter = [], 0
    y = 86
    for label, items in groups.items():
        body.append(f'<text x="34" y="{y + 4}" font-family="{MONO}" font-size="11.5" '
                    f'fill="{accent2}" letter-spacing="1.4">{esc(label.upper())}</text>')
        x = pad_x
        for item in items:
            chip_w = 20 + len(item) * 7.3
            if x + chip_w > w - 28:
                break
            body.append(
                f'<g transform="translate({x:.1f},{y - chip_h / 2 - 4})">'
                f'<rect width="{chip_w:.1f}" height="{chip_h}" rx="{chip_h / 2}" fill="#0E1626" '
                f'stroke="{accent}" stroke-opacity="0.22">'
                f'<animate attributeName="stroke-opacity" values="0.22;0.62;0.22" dur="3.6s" '
                f'begin="{counter * 0.12:.2f}s" repeatCount="indefinite"/></rect>'
                f'<text x="{chip_w / 2:.1f}" y="{chip_h / 2 + 4.2}" text-anchor="middle" '
                f'font-size="11.8" fill="#C9D6E4">{esc(item)}</text></g>')
            x += chip_w + 9
            counter += 1
        y += row_h

    svg = f'''{svg_open(w, h)}
{base_defs(accent, accent2)}
{shell(w, h, accent)}
<text x="34" y="52" font-family="{MONO}" font-size="12" fill="{accent}" letter-spacing="2.4">// TOOLBOX</text>
{''.join(body)}
</svg>'''
    return write(os.path.join(out_dir, "assets", "tools.svg"), svg)


# ---------------------------------------------------------------- the city

def load_days(stats):
    days = []
    for entry in stats["days"]:
        days.append((datetime.date.fromisoformat(entry["date"]), int(entry["count"])))
    days.sort()
    return days


def streaks(days):
    best = current = running = 0
    for _, count in days:
        running = running + 1 if count else 0
        best = max(best, running)
    for _, count in reversed(days):
        if count:
            current += 1
        else:
            break
    return best, current


def build_city(cfg, stats, out_dir):
    accent, accent2 = cfg["accent"], cfg["accent2"]
    days = load_days(stats)
    total = sum(c for _, c in days)
    active = sum(1 for _, c in days if c)
    best_streak, current_streak = streaks(days)
    peak_date, peak = max(days, key=lambda d: d[1])
    top = max(c for _, c in days) or 1

    first = days[0][0]
    anchor = first - datetime.timedelta(days=(first.weekday() + 1) % 7)
    cells = {}
    for date, count in days:
        col = (date - anchor).days // 7
        row = (date.weekday() + 1) % 7
        cells[(col, row)] = count
    cols = max(col for col, _ in cells) + 1

    # lattice: one step right per week, one step back-left per weekday
    cw, cd = 14.0, 1.4          # column (week) step
    rw, rd = 9.0, 13.0          # row (weekday) step
    ux, uy = 13.0, 1.3          # footprint edge along the week axis
    vx, vy = -8.3, 12.0         # footprint edge along the weekday axis
    max_bh, cycle = 104.0, 13.0

    min_x = -(cols and 6) * rw + vx
    max_x = (cols - 1) * cw + ux
    shift_x = (PANEL_W - (max_x - min_x)) / 2 - min_x
    shift_y = 172.0

    def quad(points):
        return " ".join("%.1f %.1f" % p for p in points)

    buildings = []
    for (col, row), count in sorted(cells.items(), key=lambda kv: (kv[0][0] * cd + kv[0][1] * rd, kv[0][0])):
        ox, oy = col * cw - row * rw, col * cd + row * rd
        p0, p1 = (0.0, 0.0), (ux, uy)
        p2, p3 = (ux + vx, uy + vy), (vx, vy)
        if not count:
            buildings.append(
                '<path transform="translate(%.1f,%.1f)" d="M %s Z" fill="#0B1220" '
                'stroke="#182435" stroke-width="0.6"/>'
                % (ox, oy, quad([p0, p1, p2, p3])))
            continue
        strength = math.sqrt(count / top)
        bh = 6.0 + max_bh * strength
        face = mix("#1D3348", accent, min(1.0, 0.22 + strength * 0.88))
        up = lambda p: (p[0], p[1] - bh)
        front = quad([p3, p2, up(p2), up(p3)])
        side = quad([p1, p2, up(p2), up(p1)])
        roof = quad([up(p0), up(p1), up(p2), up(p3)])
        delay = col * 0.021 + row * 0.05
        buildings.append(
            '<g transform="translate(%.1f,%.1f)">'
            '<animateTransform attributeName="transform" type="translate" additive="sum" '
            'values="0 %.1f;0 0;0 0" keyTimes="0;0.10;1" dur="%ss" begin="%.2fs" '
            'calcMode="spline" keySplines="0.16 0.9 0.3 1;0 0 1 1" repeatCount="indefinite"/>'
            '<path d="M %s Z" fill="%s"/>'
            '<path d="M %s Z" fill="%s"/>'
            '<path d="M %s Z" fill="%s"/>'
            '</g>'
            % (ox, oy, bh, cycle, delay, front, shade(face, 0.52),
               side, shade(face, 0.34), roof, face))

    def tile(x, value, label, colour):
        return ('<g transform="translate(%d,384)">'
                '<rect x="0" y="0" width="188" height="62" rx="12" fill="#0A1120" '
                'stroke="%s" stroke-opacity="0.22"/>'
                '<text x="16" y="31" font-size="23" font-weight="700" fill="%s">%s</text>'
                '<text x="16" y="49" font-family="%s" font-size="10.5" fill="%s" '
                'letter-spacing="0.8">%s</text></g>'
                % (x, colour, colour, value, MONO, FAINT, esc(label)))

    tiles = (tile(26, "%s" % format(total, ","), "CONTRIBUTIONS / YEAR", accent)
             + tile(226, str(best_streak), "BEST STREAK (DAYS)", accent2)
             + tile(426, str(active), "ACTIVE DAYS", accent)
             + tile(626, str(peak), ("BUSIEST DAY · %s" % peak_date.strftime("%d %b")).upper(), accent2))

    langs = stats.get("languages", {})
    total_bytes = sum(langs.values()) or 1
    ordered = sorted(langs.items(), key=lambda kv: -kv[1])[:5]
    bar, legend, x, lx = [], [], 26.0, 26
    for index, (lang, size) in enumerate(ordered):
        colour = LANG_COLOUR.get(lang, mix(accent, accent2, index / max(1, len(ordered) - 1)))
        width = max(6.0, 808 * size / total_bytes)
        share = 100.0 * size / total_bytes
        bar.append('<rect x="%.1f" y="462" width="%.1f" height="8" rx="4" fill="%s" fill-opacity="0.92"/>'
                   % (x, width, colour))
        x += width + 1
        legend.append('<g transform="translate(%d,492)"><circle cx="4" cy="-4" r="4" fill="%s"/>'
                      '<text x="15" y="0" font-size="11.5" fill="%s">%s '
                      '<tspan fill="%s">%.1f%%</tspan></text></g>'
                      % (lx, colour, DIM, esc(lang), FAINT, share))
        lx += 54 + len(lang) * 7
    repos = stats.get("public_repos", 0)

    w, h = PANEL_W, 518
    svg = """%s
%s
<defs>
  <linearGradient id="wave" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="%s" stop-opacity="0"/>
    <stop offset="0.45" stop-color="%s" stop-opacity="0.38"/>
    <stop offset="0.55" stop-color="%s" stop-opacity="0.32"/>
    <stop offset="1" stop-color="%s" stop-opacity="0"/>
  </linearGradient>
  <clipPath id="cityclip"><rect x="1" y="50" width="%d" height="300"/></clipPath>
</defs>
%s
<text x="26" y="36" font-family="%s" font-size="12" fill="%s" letter-spacing="2.2">// CONTRIBUTION CITY</text>
<text x="%d" y="36" text-anchor="end" font-family="%s" font-size="10.5" fill="%s">%s → %s · %d public repos</text>
<g clip-path="url(#cityclip)">
  <g transform="translate(%.1f,%.1f)">%s</g>
  <g style="mix-blend-mode:screen">
    <rect x="-260" y="50" width="190" height="300" fill="url(#wave)" opacity="0.5">
      <animate attributeName="x" values="-260;%d;%d" keyTimes="0;0.55;1" dur="%ss"
        begin="%.2fs" repeatCount="indefinite"/>
    </rect>
  </g>
</g>
%s
%s
%s
<text x="%d" y="492" text-anchor="end" font-family="%s" font-size="10" fill="%s">
  one building per day · taller = more commits · current streak %dd
</text>
</svg>""" % (svg_open(w, h), base_defs(accent, accent2), accent, accent, accent2, accent2,
             w - 2, shell(w, h, accent), MONO, accent, w - 26, MONO, FAINT,
             esc(days[0][0].strftime("%b %Y")), esc(days[-1][0].strftime("%b %Y")), repos,
             shift_x, shift_y, "".join(buildings), w + 40, w + 40, cycle, cycle * 0.18,
             tiles, "".join(bar), "".join(legend), w - 26, MONO, FAINT, current_streak)
    return write(os.path.join(out_dir, "assets", "city.svg"), svg)


def build_fish(cfg, stats, out_dir):
    accent, accent2 = cfg["accent"], cfg["accent2"]
    days = load_days(stats)
    top = max(c for _, c in days) or 1
    first = days[0][0]
    anchor = first - datetime.timedelta(days=(first.weekday() + 1) % 7)
    cells = {}
    for date, count in days:
        col = (date - anchor).days // 7
        row = (date.weekday() + 1) % 7
        cells[(col, row)] = count
    cols = max(col for col, _ in cells) + 1

    size, gap = 11, 3
    step = size + gap
    ox = round((PANEL_W - (cols * step - gap)) / 2)
    oy = 76
    w, h = PANEL_W, oy + 7 * step + 56

    squares, empties = [], []
    for row in range(7):
        order = range(cols) if row % 2 == 0 else range(cols - 1, -1, -1)
        for col in order:
            if (col, row) not in cells:
                continue
            count = cells[(col, row)]
            x, y = ox + col * step, oy + row * step
            if count:
                fill = mix("#16304A", accent, min(1.0, 0.3 + math.sqrt(count / top) * 0.8))
                squares.append('<rect x="%d" y="%d" width="%d" height="%d" rx="2.5" fill="%s"/>'
                               % (x, y, size, size, fill))
            else:
                squares.append('<rect x="%d" y="%d" width="%d" height="%d" rx="2.5" fill="#0B1220" '
                               'stroke="#1A2535" stroke-width="0.7"/>' % (x, y, size, size))
                empties.append((x + size / 2.0, y + size / 2.0))

    # time the swim by distance travelled, so the fish keeps a steady speed
    spans = [0.0]
    for i in range(1, len(empties)):
        (x0, y0), (x1, y1) = empties[i - 1], empties[i]
        spans.append(spans[-1] + math.hypot(x1 - x0, y1 - y0))
    length = spans[-1] or 1.0
    # SMIL needs the first key time at 0 and the last at exactly 1, or the
    # whole animation is dropped and the fish never leaves the first square.
    keytimes = [s / length for s in spans]
    keytimes[0], keytimes[-1] = 0.0, 1.0
    dur = min(72.0, max(34.0, length / 95.0))

    moves = ";".join("%.1f %.1f" % p for p in empties)
    times = ";".join("%.4f" % t for t in keytimes)
    flip_times = ";".join("%.4f" % min(t, 0.9995) for t in keytimes)
    facing = ";".join("-1 1" if (round((y - oy) / step) % 2) else "1 1" for _, y in empties)

    food = []
    for index, (x, y) in enumerate(empties):
        eaten = min(max(keytimes[index], 0.0005), 0.96)
        gone = min(eaten + 0.01, 0.97)
        food.append('<circle cx="%.1f" cy="%.1f" r="2" fill="%s" fill-opacity="0.9">'
                    '<animate attributeName="r" values="2;2;0;0;2" keyTimes="0;%.4f;%.4f;0.995;1" '
                    'dur="%.0fs" repeatCount="indefinite"/></circle>'
                    % (x, y, accent2, eaten, gone, dur))

    body = (
        '<ellipse cx="0" cy="0" rx="20" ry="11" fill="url(#halo)"/>'
        '<g><animateTransform attributeName="transform" type="rotate" '
        'values="-16 -7 0;16 -7 0;-16 -7 0" dur="0.5s" repeatCount="indefinite"/>'
        '<path d="M-7 0 L-17 -7.5 Q-13.5 0 -17 7.5 Z" fill="%(a2)s" fill-opacity="0.85"/></g>'
        '<path d="M-2 -4.6 Q0.5 -11 7 -6.5 Z" fill="%(a2)s" fill-opacity="0.7"/>'
        '<path d="M-2 4.6 Q0 9.5 5 6 Z" fill="%(a2)s" fill-opacity="0.5"/>'
        '<ellipse cx="0" cy="0" rx="11" ry="6" fill="url(#scales)"/>'
        '<ellipse cx="1" cy="2" rx="7.5" ry="2.6" fill="#ffffff" fill-opacity="0.16"/>'
        '<circle cx="6.4" cy="-1.6" r="2.1" fill="#F2FBE8"/>'
        '<circle cx="7" cy="-1.6" r="1.1" fill="#05080F"/>'
    ) % {"a2": accent2}

    bubbles = "".join(
        '<circle cx="%d" cy="0" r="%.1f" fill="%s" fill-opacity="0">'
        '<animate attributeName="fill-opacity" values="0;0.5;0" dur="1.6s" begin="%.2fs" '
        'repeatCount="indefinite"/>'
        '<animate attributeName="cy" values="-2;-11" dur="1.6s" begin="%.2fs" '
        'repeatCount="indefinite"/></circle>'
        % (-19 - i * 5, 1.6 - i * 0.35, accent2, i * 0.45, i * 0.45) for i in range(3))

    fish = ('<g transform="translate(%.1f,%.1f)">'
            '<animateTransform attributeName="transform" type="translate" values="%s" '
            'keyTimes="%s" dur="%.0fs" repeatCount="indefinite"/>'
            '<g><animateTransform attributeName="transform" type="scale" values="%s" keyTimes="%s" '
            'calcMode="discrete" dur="%.0fs" repeatCount="indefinite"/>'
            '<g><animateTransform attributeName="transform" type="translate" '
            'values="0 -1.2;0 1.2;0 -1.2" dur="1.9s" repeatCount="indefinite"/>'
            '%s%s</g></g></g>'
            % (empties[0][0], empties[0][1], moves, times, dur, facing, flip_times, dur,
               bubbles, body))

    legend_cells = []
    for i in range(5):
        cell_fill = "#0B1220" if i == 0 else mix("#16304A", accent, 0.3 + 0.7 * i / 4)
        cell_stroke = ' stroke="#1A2535" stroke-width="0.7"' if i == 0 else ""
        legend_cells.append('<rect x="%d" y="%d" width="11" height="11" rx="2.5" fill="%s"%s/>'
                            % (PANEL_W - 150 + i * 16, h - 30, cell_fill, cell_stroke))

    svg = """%s
%s
<defs>
  <radialGradient id="water" cx="0.5" cy="0.4" r="0.72">
    <stop offset="0" stop-color="%s" stop-opacity="0.08"/>
    <stop offset="1" stop-color="%s" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="halo" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0" stop-color="%s" stop-opacity="0.35"/>
    <stop offset="1" stop-color="%s" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="scales" x1="0" y1="0" x2="1" y2="0.6">
    <stop offset="0" stop-color="%s"/>
    <stop offset="0.55" stop-color="%s"/>
    <stop offset="1" stop-color="#F4FFE3"/>
  </linearGradient>
</defs>
%s
<rect x="1" y="54" width="%d" height="%d" fill="url(#water)"/>
<text x="26" y="36" font-family="%s" font-size="12" fill="%s" letter-spacing="2.2">// FISH TANK</text>
<text x="%d" y="36" text-anchor="end" font-family="%s" font-size="10.5" fill="%s">%d empty days on the menu</text>
%s
%s
%s
<text x="26" y="%d" font-size="11.5" fill="%s">The fish swims the days you did not commit, and eats them. Days with contributions stay put.</text>
<text x="%d" y="%d" text-anchor="end" font-family="%s" font-size="10" fill="%s">less</text>
%s
<text x="%d" y="%d" text-anchor="end" font-family="%s" font-size="10" fill="%s">more</text>
</svg>""" % (svg_open(w, h), base_defs(accent, accent2), accent2, accent2,
             accent, accent, accent2, accent,
             shell(w, h, accent), w - 2, 7 * step + 22, MONO, accent, w - 26, MONO, FAINT,
             len(empties), "".join(squares), "".join(food), fish, h - 21, FAINT,
             PANEL_W - 166, h - 21, MONO, FAINT, "".join(legend_cells),
             PANEL_W - 24, h - 21, MONO, FAINT)
    return write(os.path.join(out_dir, "assets", "fish.svg"), svg)


# ---------------------------------------------------------------- readme

def build_readme(cfg, stats, out_dir):
    user = cfg["username"]
    base = "assets"
    link_row = []
    for link in cfg["links"]:
        slug = link["label"].lower().replace(" ", "-")
        link_row.append(f'<a href="{link["url"]}"><img src="{base}/link-{slug}.svg" '
                        f'alt="{link["label"]}" height="46"></a>')

    card_rows = []
    for index, project in enumerate(cfg["projects"]):
        links = project.get("links") or [{"url": project.get("url", "")}]
        target = links[0]["url"]
        card_rows.append('  <a href="%s"><img src="%s/project-%d.svg" alt="%s" width="860"></a>'
                         % (target, base, index + 1, esc(project["name"])))

    generated = stats.get("generated", "")
    readme = f'''<p align="center">
  <img src="{base}/hero.svg" alt="{cfg['name']}" width="860">
</p>

<p align="center">
  <img src="{base}/about.svg" alt="About" width="860">
</p>

<p align="center">
  {' '.join(link_row)}
</p>

<p align="center">
  <img src="{base}/city.svg" alt="Contribution city" width="860">
</p>

<p align="center">
  <img src="{base}/fish.svg" alt="Contribution fish tank" width="860">
</p>

<h3 align="center">Featured work</h3>

<p align="center">
{(chr(10) + chr(10)).join(card_rows)}
</p>

<p align="center">
  <img src="{base}/tools.svg" alt="Toolbox" width="860">
</p>

<p align="center">
  <sub>The city and the fish are redrawn every morning by a GitHub Action · last build {generated}</sub>
</p>
'''
    return write(os.path.join(out_dir, "README.md"), readme)


# ------------------------------------------------------------------- main

def main():
    cfg_path = sys.argv[1] if len(sys.argv) > 1 else "profile.json"
    out_dir = sys.argv[2] if len(sys.argv) > 2 else os.path.dirname(os.path.abspath(cfg_path))
    with open(cfg_path, encoding="utf-8") as handle:
        cfg = json.load(handle)
    stats_path = os.path.join(os.path.dirname(os.path.abspath(cfg_path)), "data", "stats.json")
    with open(stats_path, encoding="utf-8") as handle:
        stats = json.load(handle)

    made = [build_hero(cfg, out_dir), build_about(cfg, out_dir)]
    made += build_links(cfg, out_dir)
    made += build_projects(cfg, out_dir)
    made += [build_tools(cfg, out_dir),
             build_city(cfg, stats, out_dir),
             build_fish(cfg, stats, out_dir),
             build_readme(cfg, stats, out_dir)]
    for path in made:
        print("wrote", os.path.relpath(path, out_dir), os.path.getsize(path), "bytes")


if __name__ == "__main__":
    main()
