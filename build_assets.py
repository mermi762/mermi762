"""assets/*.svg üretir. Metinleri CONFIG'ten değiştir, `python build_assets.py` çalıştır."""
import base64
import json
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape as e

CONFIG = {
    "name": "Mermi",
    "title": "Software Developer",
    "tagline": "Building clean, fast and reliable software.",
    "initial": "m",
    "tech": [  # (etiket, icons/ dosya adı, renk) - şablondaki sıra ve renkler
        ("HTML", "html5", "#E34F26"), ("CSS", "css3", "#1572B6"),
        ("JavaScript", "javascript", "#F7DF1E"), ("Node.js", "nodejs", "#339933"),
        ("Python", "python", "#3776AB"), ("PHP", "php", "#777BB4"),
        ("MySQL", "mysql", "#4479A1"), ("MongoDB", "mongodb", "#47A248"),
        ("JSON", "json", "#FFFFFF"), ("Bootstrap", "bootstrap", "#7952B3"),
    ],
    "cards": [  # dosya, başlık, alt metin, simge harfi, vurgu rengi
        ("github", "GitHub", "Follow me on GitHub!", "G", "#e6edf3"),
        ("discord", "Discord", "Add me on Discord!", "D", "#8b9dff"),
    ],
    "activity": ("Currently building", "side projects", "C"),
}
DISCORD_ID = "1520788737452277872"
FONT = "Segoe UI, Helvetica, Arial, sans-serif"
OUT = Path(__file__).parent / "assets"


def write(name, body, w, h):
    (OUT / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{body}</svg>',
        encoding="utf-8")


def discord_avatar():
    """Discord fotoğrafını base64 olarak döndürür, alınamazsa None."""
    try:
        def get(url):
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "profile-readme"}), timeout=15) as r:
                return r.read()
        u = json.loads(get(f"https://api.lanyard.rest/v1/users/{DISCORD_ID}"))["data"]["discord_user"]
        cols = (u.get("display_name_styles") or {}).get("colors") or []
        if cols:
            CONFIG["name_color"] = f"#{cols[0]:06x}"
        return base64.b64encode(get(f"https://cdn.discordapp.com/avatars/{u['id']}/{u['avatar']}.png?size=256")).decode()
    except Exception:
        return None


def name_font():
    f = Path(__file__).parent / "fonts" / "NewRocker.ttf"
    return "@font-face{font-family:'New Rocker';src:url(data:font/ttf;base64," + base64.b64encode(f.read_bytes()).decode() + ")}"


def header():
    c = CONFIG
    photo = discord_avatar()
    face = (f'<image href="data:image/png;base64,{photo}" x="576" y="86" width="142" height="142" clip-path="url(#ac)"/>'
            if photo else f'<circle cx="647" cy="157" r="71" fill="url(#av)" stroke="#444" stroke-width="2"/>'
            f'<text x="647" y="183" text-anchor="middle" font-family="{FONT}" font-size="76" font-weight="700" fill="#dfe6f5">{e(c["initial"])}</text>')
    body = f'''
<defs>
  <style>{name_font()}</style>
  <filter id="cl" x="0" y="0" width="100%" height="100%">
    <feTurbulence type="fractalNoise" baseFrequency="0.006 0.012" numOctaves="5" seed="7"><animate attributeName="baseFrequency" dur="24s" repeatCount="indefinite" values="0.006 0.012;0.0075 0.010;0.006 0.012"/></feTurbulence>
    <feColorMatrix values="0 0 0 0 0.75  0 0 0 0 0.75  0 0 0 0 0.78  0 0 0 1.6 -0.55"/>
  </filter>
  <linearGradient id="fd" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#fff"/><stop offset="0.35" stop-color="#fff" stop-opacity="0.55"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
  </linearGradient>
  <clipPath id="ac"><circle cx="647" cy="157" r="71"/></clipPath>
  <mask id="m"><rect width="860" height="300" fill="url(#fd)"/></mask>
  <radialGradient id="av" cx="0.35" cy="0.3" r="0.9"><stop offset="0" stop-color="#3b4a6b"/><stop offset="1" stop-color="#12161f"/></radialGradient>
</defs>
<clipPath id="rc"><rect x="0.5" y="0.5" width="859" height="299" rx="12"/></clipPath>
<g clip-path="url(#rc)"><rect width="860" height="300" fill="#1c1c1c"/>
<rect width="860" height="300" filter="url(#cl)" mask="url(#m)" opacity="0.5"/></g>
<rect x="0.5" y="0.5" width="859" height="299" rx="12" fill="none" stroke="#2d2d2d"/>
<text x="72" y="148" font-family="'New Rocker', {FONT}" font-size="54" fill="{c.get("name_color", "#f2f2f2")}">{e(c["name"])}</text>
<text x="72" y="178" font-family="{FONT}" font-size="14" fill="#8a8a8a">{e(c["title"])}</text>
<text x="72" y="210" font-family="{FONT}" font-size="14" fill="#b5b5b5">{e(c["tagline"])}</text>
<circle cx="647" cy="157" r="79" fill="none" stroke="#2c2c2c" stroke-width="2"/>
{face}
<circle cx="647" cy="157" r="71" fill="none" stroke="#444" stroke-width="2"/>
<circle cx="703" cy="212" r="15" fill="#141414"/>
<circle cx="703" cy="212" r="9" fill="#3fb950"><animate attributeName="opacity" values="1;0.35;1" dur="2s" repeatCount="indefinite"/></circle>'''
    write("header.svg", body, 860, 300)


def section(name, label):
    write(f"sec-{name}.svg", f'''
<text x="0" y="16" font-family="{FONT}" font-size="12.5" font-weight="600" fill="#7d7d7d" letter-spacing="0.6">{e(label.upper())}</text>
<line x1="0" y1="30" x2="690" y2="30" stroke="#2a2a2a"/>''', 690, 34)


def icon(name, color=None):
    """icons/<name>.svg (Devicon) içeriğini döndürür; renk verilirse tek renge boyar."""
    import re
    svg = (Path(__file__).parent / "icons" / f"{name}.svg").read_text(encoding="utf-8")
    inner = re.sub(r"^<svg[^>]*>|</svg>\s*$", "", svg.strip())
    return f'<g fill="{color}">{inner}</g>' if color else inner


def tech():
    step, items = 150, CONFIG["tech"]
    total = step * len(items)

    def group(offset):
        out = []
        for i, (label, name, color) in enumerate(items):
            x = offset + i * step
            out.append(
                f'<g transform="translate({x} 14) scale(0.0273)">{icon(name, color)}</g>'
                f'<text x="{x+40}" y="34" font-family="{FONT}" font-size="13" font-weight="600" fill="#a8a8a8">{e(label)}</text>')
        return "".join(out)

    body = f'''
<defs>
  <linearGradient id="ef" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#000"/><stop offset="0.08" stop-color="#fff"/><stop offset="0.92" stop-color="#fff"/><stop offset="1" stop-color="#000"/>
  </linearGradient>
  <mask id="em"><rect width="690" height="56" fill="url(#ef)"/></mask>
</defs>
<rect x="0.5" y="0.5" width="689" height="55" rx="10" fill="#1c1c1c" stroke="#2d2d2d"/>
<g mask="url(#em)"><g>
  <animateTransform attributeName="transform" type="translate" from="0 0" to="-{total} 0" dur="{len(items)*3}s" repeatCount="indefinite"/>
  {group(0)}{group(total)}{group(total*2)}
</g></g>'''
    write("tech.svg", body, 690, 56)


def card(fname, title, sub, glyph, color):
    write(f"card-{fname}.svg", f'''
<rect x="0.5" y="0.5" width="339" height="65" rx="10" fill="#1c1c1c" stroke="#2d2d2d"/>
<text x="16" y="29" font-family="{FONT}" font-size="14" font-weight="700" fill="#e6e6e6">{e(title)}</text>
<text x="16" y="49" font-family="{FONT}" font-size="12" fill="#9a9a9a">{e(sub)}</text>
<circle cx="304" cy="33" r="14" fill="none" stroke="{color}" stroke-opacity="0.55"/>
<text x="304" y="38" text-anchor="middle" font-family="{FONT}" font-size="13" font-weight="700" fill="{color}">{e(glyph)}</text>''', 340, 66)


def activity():
    t, s, g = CONFIG["activity"]
    write("activity.svg", f'''
<rect x="0.5" y="0.5" width="689" height="65" rx="10" fill="#161616" stroke="#2a2a2a"/>
<rect x="16" y="14" width="38" height="38" rx="9" fill="#5865f2"/>
<text x="35" y="40" text-anchor="middle" font-family="{FONT}" font-size="18" font-weight="700" fill="#fff">{e(g)}</text>
<text x="68" y="31" font-family="{FONT}" font-size="14" font-weight="700" fill="#e6e6e6">{e(t)}</text>
<text x="68" y="49" font-family="{FONT}" font-size="12" fill="#2ecc8f">{e(s)}</text>
<g transform="translate(655 33)">
  <circle r="12" fill="none" stroke="#2f2f2f" stroke-width="3"/>
  <path d="M0 -12 A12 12 0 0 1 12 0" fill="none" stroke="#cfcfcf" stroke-width="3" stroke-linecap="round">
    <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="2.4s" repeatCount="indefinite"/>
  </path>
</g>''', 690, 66)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    header()
    for n, l in [("dev", "Development"), ("activity", "Activity"), ("contact", "Contact")]:
        section(n, l)
    tech()
    for c in CONFIG["cards"]:
        card(*c)
    print("ok")
