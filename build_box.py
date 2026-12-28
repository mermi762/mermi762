"""Tek kutu profil kartının statik parçalarını discord-card/api/_static.js içine yazar.
Kullanım: python build_box.py  (avatar / isim rengi değişince yeniden çalıştır)"""
import base64
import json
import re
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape as e

import build_assets as ba

C = ba.CONFIG
FONT = ba.FONT
OUT = Path(__file__).resolve().parent.parent / "discord-card" / "api" / "_static.js"
W, H = 860, 729
BOX, CARD, LINE = "#151515", "#1f1f1f", "#2d2d2d"


def lanyard_user():
    req = urllib.request.Request(f"https://api.lanyard.rest/v1/users/{ba.DISCORD_ID}", headers={"User-Agent": "profile-readme"})
    return json.load(urllib.request.urlopen(req, timeout=15))["data"]["discord_user"]


def avatar_b64(u):
    url = f"https://cdn.discordapp.com/avatars/{u['id']}/{u['avatar']}.png?size=256"
    req = urllib.request.Request(url, headers={"User-Agent": "profile-readme"})
    return base64.b64encode(urllib.request.urlopen(req, timeout=15).read()).decode()


def label(y, text):
    return (f'<text x="40" y="{y}" font-family="{FONT}" font-size="12.5" font-weight="600" fill="#7d7d7d" letter-spacing="0.6">{e(text.upper())}</text>'
            f'<line x1="40" y1="{y+14}" x2="820" y2="{y+14}" stroke="{LINE}"/>')


def strip(y):
    step, items = 150, C["tech"]
    total = step * len(items)

    def group(off):
        out = []
        for i, (lbl, name, color) in enumerate(items):
            x = off + i * step
            out.append(f'<g transform="translate({x} 14) scale(0.0273)">{ba.icon(name, color)}</g>'
                       f'<text x="{x+40}" y="34" font-family="{FONT}" font-size="13" font-weight="600" fill="#a8a8a8">{e(lbl)}</text>')
        return "".join(out)

    return (f'<rect x="40.5" y="{y+0.5}" width="779" height="55" rx="10" fill="{CARD}" stroke="{LINE}"/>'
            f'<g transform="translate(40 {y})" mask="url(#bx-em)"><g>'
            f'<animateTransform attributeName="transform" type="translate" from="0 0" to="-{total} 0" dur="{len(items)*3}s" repeatCount="indefinite"/>'
            f'{group(0)}{group(total)}{group(total*2)}</g></g>')


def logo_path(name):
    """icons/<name>.svg (simple-icons, 24x24) içindeki path d değeri."""
    return re.search(r'<path d="([^"]+)"', (Path(__file__).parent / "icons" / f"{name}.svg").read_text(encoding="utf-8")).group(1)


def contact_card(x, y, title, sub, logo, color):
    return (f'<svg x="{x}" y="{y}" width="385" height="75" viewBox="0 0 340 66">'
            f'<rect x="0.5" y="0.5" width="339" height="65" rx="10" fill="{CARD}" stroke="{LINE}"/>'
            f'<text x="16" y="29" font-family="{FONT}" font-size="14" font-weight="700" fill="#e6e6e6">{e(title)}</text>'
            f'<text x="16" y="49" font-family="{FONT}" font-size="12" fill="#9a9a9a">{e(sub)}</text>'
            f'<path transform="translate(290 19) scale(1.17)" fill="{color}" d="{logo_path(logo)}"/></svg>')


def main():
    u = lanyard_user()
    cols = (u.get("display_name_styles") or {}).get("colors") or []
    name_color = f"#{cols[0]:06x}" if cols else "#f2f2f2"
    photo = avatar_b64(u)
    top = f'''<defs>
<clipPath id="bx-rc"><rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="14"/></clipPath>
<filter id="bx-cl" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.006 0.012" numOctaves="5" seed="7"><animate attributeName="baseFrequency" dur="24s" repeatCount="indefinite" values="0.006 0.012;0.0075 0.010;0.006 0.012"/></feTurbulence><feColorMatrix values="0 0 0 0 0.75  0 0 0 0 0.75  0 0 0 0 0.78  0 0 0 1.6 -0.55"/></filter>
<linearGradient id="bx-fd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset="0.35" stop-color="#fff" stop-opacity="0.55"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<mask id="bx-m"><rect width="{W}" height="300" fill="url(#bx-fd)"/></mask>
<clipPath id="bx-ac"><circle cx="647" cy="157" r="71"/></clipPath>
<linearGradient id="bx-ef" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#000"/><stop offset="0.08" stop-color="#fff"/><stop offset="0.92" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>
<mask id="bx-em"><rect width="780" height="56" fill="url(#bx-ef)"/></mask>
</defs>
<g clip-path="url(#bx-rc)"><rect width="{W}" height="{H}" fill="{BOX}"/><rect width="{W}" height="300" filter="url(#bx-cl)" mask="url(#bx-m)" opacity="0.5"/></g>
<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="14" fill="none" stroke="{LINE}"/>
<text x="72" y="152" font-family="'New Rocker', {FONT}" font-size="54" fill="{name_color}">{e(C["name"])}</text>
<text x="72" y="182" font-family="{FONT}" font-size="14" fill="#8a8a8a">{e(C["title"])}</text>
<text x="72" y="212" font-family="{FONT}" font-size="14" fill="#b5b5b5">{e(C["tagline"])}</text>
<circle cx="647" cy="157" r="79" fill="none" stroke="#2c2c2c" stroke-width="2"/>
<image href="data:image/png;base64,{photo}" x="576" y="86" width="142" height="142" clip-path="url(#bx-ac)"/>
<circle cx="647" cy="157" r="71" fill="none" stroke="#444" stroke-width="2"/>
<circle cx="703" cy="212" r="15" fill="{BOX}"/><circle cx="703" cy="212" r="9" fill="#3fb950"><animate attributeName="opacity" values="1;0.35;1" dur="2s" repeatCount="indefinite"/></circle>
{label(336, "Development")}{strip(362)}{label(452, "Activity")}'''
    contact = label(588, "Contact") + "".join(contact_card(x, 614, *c) for x, c in [
        (40, ("GitHub", "Follow me on GitHub!", "github", "#e6edf3")),
        (435, ("Discord", "Add me on Discord!", "discord", "#5865f2"))])
    OUT.write_text("// build_box.py tarafından üretildi\nmodule.exports = " + json.dumps({"top": top, "contact": contact, "W": W, "H": H}) + ";\n", encoding="utf-8")
    print("ok", OUT.stat().st_size)


main()
