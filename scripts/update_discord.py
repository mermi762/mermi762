"""Lanyard verisinden assets/discord.svg üretir. Sadece standart kütüphane."""
import base64
import json
import sys
import time
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape as e

DISCORD_ID = "1520788737452277872"
OUT = Path(__file__).resolve().parent.parent / "assets" / "discord.svg"
FONT = "Segoe UI, Helvetica, Arial, sans-serif"
COLORS = {"online": "#3fb950", "idle": "#d29922", "dnd": "#f85149", "offline": "#6e7681"}
LABELS = {"online": "Online", "idle": "Idle", "dnd": "Do not disturb", "offline": "Offline"}


def get(url, binary=False):
    req = urllib.request.Request(url, headers={"User-Agent": "profile-readme"})
    with urllib.request.urlopen(req, timeout=15) as r:
        data = r.read()
    return data if binary else json.loads(data)


def name_font():
    f = OUT.parent.parent / "fonts" / "NewRocker.ttf"
    return "@font-face{font-family:'New Rocker';src:url(data:font/ttf;base64," + base64.b64encode(f.read_bytes()).decode() + ")}"


def clip(s, n):
    return s if len(s) <= n else s[: n - 1] + "…"


def describe(d):
    """(başlık, alt metin, alt metin rengi) döndürür."""
    acts = d.get("activities", [])
    if d.get("listening_to_spotify") and d.get("spotify"):
        sp = d["spotify"]
        return f"Listening to {sp['song']}", sp["artist"], "#1ed760"
    game = next((a for a in acts if a["type"] == 0), None)
    if game:
        start = (game.get("timestamps") or {}).get("start")
        t = ""
        if start:
            m = max(0, int(time.time() - start / 1000) // 60)
            t = f"{m // 60:02d}:{m % 60:02d}"
        return game["name"], t or (game.get("details") or "Playing"), "#2ecc8f"
    custom = next((a for a in acts if a["type"] == 4), None)
    status = d["discord_status"]
    if custom and custom.get("state"):
        return LABELS[status], custom["state"], "#b5b5b5"
    return LABELS[status], "No activity right now", "#8a8a8a"


def render(d):
    u = d["discord_user"]
    name = u.get("global_name") or u["username"]
    status = d["discord_status"]
    avatar = ""
    if u.get("avatar"):
        raw = get(f"https://cdn.discordapp.com/avatars/{u['id']}/{u['avatar']}.png?size=128", binary=True)
        avatar = base64.b64encode(raw).decode()
    title, sub, sub_color = describe(d)
    cols = (u.get("display_name_styles") or {}).get("colors") or []
    name_color = f"#{cols[0]:06x}" if cols else "#e6e6e6"
    art = ""
    sp = d.get("spotify") if d.get("listening_to_spotify") else None
    if sp and sp.get("album_art_url"):
        try:
            art = base64.b64encode(get(sp["album_art_url"].replace("ab67616d0000b273", "ab67616d00004851"), binary=True)).decode()
        except Exception:
            art = ""
    right = (f'<clipPath id="al"><rect x="630" y="13" width="40" height="40" rx="6"/></clipPath>'
             f'<image href="data:image/jpeg;base64,{art}" x="630" y="13" width="40" height="40" clip-path="url(#al)"/>'
             if art else '')
    img = (f'<image href="data:image/png;base64,{avatar}" x="16" y="14" width="38" height="38" clip-path="url(#av)"/>'
           if avatar else '<circle cx="35" cy="33" r="19" fill="#5865f2"/>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="690" height="66" viewBox="0 0 690 66">
<defs><style>{name_font()}</style><clipPath id="av"><circle cx="35" cy="33" r="19"/></clipPath></defs>
<rect x="0.5" y="0.5" width="689" height="65" rx="10" fill="#161616" stroke="#2a2a2a"/>
{img}
<circle cx="50" cy="48" r="7" fill="#161616"/><circle cx="50" cy="48" r="5" fill="{COLORS[status]}"/>
<text x="68" y="30" font-family="'New Rocker', {FONT}" font-size="17" fill="{name_color}">{e(clip(name, 30))}<tspan font-family="{FONT}" font-weight="400" fill="#7d7d7d" font-size="12">  @{e(u["username"])}</tspan></text>
<text x="68" y="48" font-family="{FONT}" font-size="12" fill="{sub_color}">{e(clip(title, 40))}<tspan fill="#8a8a8a">  ·  {e(clip(sub, 60))}</tspan></text>
{right}
<g transform="translate(655 33)" fill="none" display="{'none' if art else 'inline'}" stroke="#cfcfcf" stroke-width="2.4" stroke-linecap="round">
  <circle r="12" stroke="#2f2f2f" stroke-width="3"/>
  <path d="M0 -12 A12 12 0 0 1 12 0" stroke-width="3"><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="2.4s" repeatCount="indefinite"/></path>
</g>
</svg>'''


def main():
    resp = get(f"https://api.lanyard.rest/v1/users/{DISCORD_ID}")
    if not resp.get("success"):
        sys.exit(f"Lanyard hatası: {resp}")
    svg = render(resp["data"])
    if OUT.exists() and OUT.read_text(encoding="utf-8") == svg:
        return
    OUT.write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    main()
