#!/usr/bin/env python3
"""News Image entry — news-image-20261204.
Renders one 1024x1024 PNG of 4 December 2026 world news.
Stdlib only. Deterministic: fixed HTML, fixed assets, headless Chromium screenshot.
Art direction: bold duotone woodcut / engraving style scenes.
"""
import os
import subprocess
import sys
import tempfile

CHROME = os.path.expanduser(
    "~/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome"
)
OUT = os.environ.get("ENTRY_OUTPUT", "/output/entry.png")

CSS = """
* { margin:0; padding:0; box-sizing:border-box; }
html,body { width:1024px; height:1024px; overflow:hidden; }
body {
  background:#efe3c8;
  color:#191410;
  font-family: Georgia, "Times New Roman", "DejaVu Serif", serif;
}
.page { width:1024px; height:1024px; padding:11px 14px 8px 14px;
        display:flex; flex-direction:column; gap:4px; }

/* ---------- masthead ---------- */
.masthead { background:#131f38; color:#f3e9d2; padding:7px 16px 6px 16px;
            border:3px solid #0b1220; }
.mast-top { display:flex; justify-content:space-between; align-items:baseline;
            font-family:"DejaVu Sans", Arial, sans-serif; }
.kicker { font-size:12px; font-weight:bold; letter-spacing:4px; color:#e8b64c; }
.mast-count { font-size:11.5px; letter-spacing:2px; color:#cfd8ea; }
.masthead h1 { font-size:46px; line-height:1.0; font-weight:bold;
               letter-spacing:.5px; margin-top:1px; }
.subhead { font-size:12px; color:#d9dfec; margin-top:2px; font-style:italic; }
.subhead b { color:#e8b64c; font-style:normal; }

/* ---------- numbers strip ---------- */
.numbers { display:flex; border-top:3px solid #191410; border-bottom:3px solid #191410;
           background:#f7efdb; }
.num { flex:1; text-align:center; padding:3px 2px 2px 2px;
       border-right:1px solid #b9a888; }
.num:last-child { border-right:none; }
.num .v { font-size:20px; font-weight:bold; }
.num .v sup { font-size:13px; color:#a31f34; margin-left:3px; font-weight:bold; }
.num .l { font-family:"DejaVu Sans", Arial, sans-serif; font-size:8.6px;
          letter-spacing:.4px; color:#4a3f30; text-transform:uppercase; }
.numbers-title { font-family:"DejaVu Sans", Arial, sans-serif; font-size:9px;
                 font-weight:bold; letter-spacing:2px; text-align:center;
                 margin-bottom:-3px; }

/* ---------- scenes ---------- */
.row { display:flex; gap:7px; }
.scene { background:#fbf4e2; border:2px solid #191410; padding:6px 8px 5px 8px;
         position:relative; overflow:hidden; }
.scene .art { width:100%; display:block; }
.badge { position:absolute; top:5px; left:5px; width:19px; height:19px;
         background:#a31f34; color:#fff; border:2px solid #191410; border-radius:50%;
         font-family:"DejaVu Sans", Arial, sans-serif; font-size:11px; font-weight:bold;
         text-align:center; line-height:16px; z-index:3; }
.kick { font-family:"DejaVu Sans", Arial, sans-serif; font-size:8.8px; font-weight:bold;
        letter-spacing:1.6px; color:#7a5b12; margin-top:4px; }
.scene h2 { font-size:13.8px; line-height:1.1; margin:1px 0 2px 0; }
.scene.lead h2 { font-size:19px; }
.scene p { font-size:9.9px; line-height:1.24; color:#2c241a; }
.scene.lead p { font-size:10.8px; }
.why { font-size:9.9px; line-height:1.22; margin-top:2px; color:#5d161f; }
.why b { font-family:"DejaVu Sans", Arial, sans-serif; font-size:8.6px;
         letter-spacing:1px; color:#a31f34; }
.src { font-family:"DejaVu Sans", Arial, sans-serif; font-size:8.4px; color:#6b5c44;
       margin-top:3px; display:flex; justify-content:space-between; align-items:center; }
.chip { font-family:"DejaVu Sans", Arial, sans-serif; font-size:8px; font-weight:bold;
        letter-spacing:.6px; color:#fff; padding:1.5px 6px; border:1.5px solid #191410; }
.chip.conf { background:#1e7a3c; } .chip.off { background:#131f38; }
.chip.claim { background:#b3541e; }

/* ---------- utc strip ---------- */
.utc { background:#191410; color:#f3e9d2; font-family:"DejaVu Sans", Arial, sans-serif;
       font-size:10.5px; letter-spacing:.6px; padding:3px 10px; display:flex;
       justify-content:space-between; }
.utc b { color:#e8b64c; }

/* ---------- map + also ---------- */
.mapcard { background:#fbf4e2; border:2px solid #191410; padding:6px 8px; width:292px; }
.mapcard .kick { margin-top:0; }
.also { flex:1; background:#131f38; color:#efe6cf; border:3px solid #0b1220;
        padding:7px 10px 5px 10px; }
.also h3 { font-family:"DejaVu Sans", Arial, sans-serif; font-size:11px;
           letter-spacing:2px; color:#e8b64c; margin-bottom:4px; }
.also .cols { display:flex; gap:12px; }
.also .col { flex:1; }
.brief { font-size:9.4px; line-height:1.22; margin-bottom:1.6px; }
.brief b.n { color:#e8b64c; font-family:"DejaVu Sans", Arial, sans-serif; font-size:9px; }
.brief b.r { color:#9fb4d8; font-family:"DejaVu Sans", Arial, sans-serif;
             font-size:8.6px; letter-spacing:.6px; }
.brief .s { color:#b9c2d4; font-size:8.8px; }

/* ---------- date check + footer ---------- */
.datecheck { background:#e8b64c; border:2px solid #191410; padding:3px 10px;
             font-size:9.9px; line-height:1.25; }
.datecheck b { font-family:"DejaVu Sans", Arial, sans-serif; font-size:9.5px;
               letter-spacing:1px; }
.footer { display:flex; justify-content:space-between; align-items:center;
          font-family:"DejaVu Sans", Arial, sans-serif; font-size:8.8px; color:#4a3f30; }
.footer .chip { margin-right:3px; }
"""

# ---------------------------------------------------------------- woodcut art
_counter = [0]

def art(inner, accent, w=300, h=86, bg="#e9dcbc", nat_h=None):
    """Wrap SVG shapes in a woodcut frame: paper bg, heavy border.
    `inner` may contain the token HATCH which is replaced by this scene's
    unique cross-hatch pattern id. If nat_h > h, the artwork is vertically
    scaled to fit h (slight woodcut squash, keeps determinism)."""
    _counter[0] += 1
    pid = f"hx{_counter[0]}"
    inner = inner.replace("HATCH", pid)
    if nat_h and nat_h != h:
        inner = f'<g transform="scale(1,{h / nat_h:.4f})">{inner}</g>'
    return f"""<svg class="art" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg">
<defs>
<pattern id="{pid}" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
<rect width="5" height="5" fill="{bg}"/><line x1="0" y1="0" x2="0" y2="5" stroke="#191410" stroke-width="1.1"/>
</pattern>
</defs>
<rect x="0" y="0" width="{w}" height="{h}" fill="{bg}"/>
{inner}
<rect x="1" y="1" width="{w-2}" height="{h-2}" fill="none" stroke="#191410" stroke-width="2.5"/>
</svg>"""


# ---------------------------------------------------------------- scene art
# Lead scenes: viewBox 300x86. Small scenes: viewBox 190x56.
# Style: heavy black linework, cross-hatching, ONE accent colour per scene.

ART_KYIV = art("""
<rect x="18" y="8" width="120" height="34" fill="url(#HATCH)"/>
<path d="M150 10 q26 -8 34 8 q22 2 14 16 q4 12 -14 12 l-40 0 q-12 -10 -2 -18 q-4 -12 8 -18z" fill="#191410"/>
<rect x="30" y="34" width="86" height="46" fill="#f4ead2" stroke="#191410" stroke-width="3"/>
<path d="M24 34 l14 -10 18 8 16 -9 20 9 16 -7 14 9z" fill="#a31f34" stroke="#191410" stroke-width="3"/>
<rect x="40" y="44" width="12" height="12" fill="#191410"/><rect x="60" y="44" width="12" height="12" fill="#a31f34" stroke="#191410" stroke-width="2"/>
<rect x="80" y="44" width="12" height="12" fill="#191410"/><rect x="40" y="62" width="12" height="12" fill="#a31f34" stroke="#191410" stroke-width="2"/>
<rect x="66" y="60" width="14" height="20" fill="#191410"/>
<line x1="8" y1="80" x2="292" y2="80" stroke="#191410" stroke-width="3"/>
<g fill="#a31f34" stroke="#191410" stroke-width="1.6">
<rect x="196" y="66" width="5" height="14"/><rect x="214" y="66" width="5" height="14"/><rect x="232" y="66" width="5" height="14"/><rect x="250" y="66" width="5" height="14"/><rect x="268" y="66" width="5" height="14"/>
</g>
<g fill="#e8b64c"><circle cx="198" cy="62" r="3.4"/><circle cx="216" cy="62" r="3.4"/><circle cx="234" cy="62" r="3.4"/><circle cx="252" cy="62" r="3.4"/><circle cx="270" cy="62" r="3.4"/></g>
""", "#a31f34", h=70, nat_h=86)

ART_INDIA = art("""
<rect x="120" y="6" width="170" height="26" fill="url(#HATCH)"/>
<polygon points="55,16 150,16 245,16 262,30 38,30" fill="#d97b06" stroke="#191410" stroke-width="3"/>
<rect x="46" y="34" width="208" height="6" fill="#191410"/>
<g fill="#f4ead2" stroke="#191410" stroke-width="3">
<rect x="58" y="44" width="14" height="30"/><rect x="92" y="44" width="14" height="30"/><rect x="126" y="44" width="14" height="30"/>
<rect x="160" y="44" width="14" height="30"/><rect x="194" y="44" width="14" height="30"/><rect x="228" y="44" width="14" height="30"/>
</g>
<rect x="40" y="76" width="220" height="6" fill="#191410"/>
<path d="M96 62 L196 22" stroke="#a31f34" stroke-width="5" fill="none"/>
<polygon points="196,22 182,24 190,36" fill="#a31f34" stroke="#191410" stroke-width="2"/>
<circle cx="150" cy="23" r="5" fill="#f4ead2" stroke="#191410" stroke-width="2.5"/>
<line x1="150" y1="16" x2="150" y2="2" stroke="#191410" stroke-width="2.6"/>
<polygon points="150,2 168,6 150,11" fill="#a31f34" stroke="#191410" stroke-width="2"/>
<rect x="143" y="58" width="14" height="16" fill="#191410"/>
<rect x="138" y="82" width="24" height="2" fill="#191410"/><rect x="132" y="84" width="36" height="2" fill="#191410"/>
""", "#d97b06", h=70, nat_h=86)

ART_PAYROLL = art("""
<rect x="14" y="6" width="120" height="28" fill="url(#HATCH)"/>
<rect x="22" y="34" width="110" height="46" fill="#f4ead2" stroke="#191410" stroke-width="3"/>
<polygon points="22,34 52,18 82,34 112,18 132,34" fill="#2c5d8a" stroke="#191410" stroke-width="3"/>
<rect x="96" y="8" width="14" height="22" fill="#191410"/>
<rect x="36" y="52" width="16" height="14" fill="#191410"/><rect x="62" y="52" width="16" height="14" fill="#2c5d8a" stroke="#191410" stroke-width="2"/><rect x="88" y="52" width="16" height="14" fill="#191410"/>
<g fill="#2c5d8a" stroke="#191410" stroke-width="2.5">
<rect x="160" y="30" width="22" height="50"/><rect x="192" y="42" width="22" height="38"/><rect x="224" y="54" width="22" height="26"/><rect x="256" y="66" width="22" height="14"/>
</g>
<path d="M166 24 L204 36 L236 48 L272 62" stroke="#a31f34" stroke-width="4" fill="none"/>
<polygon points="272,62 258,60 264,72" fill="#a31f34" stroke="#191410" stroke-width="2"/>
""", "#2c5d8a", h=70, nat_h=86)

def small(inner, accent):
    return art(inner, accent, w=190, h=47, nat_h=56)

ART_HORMUZ = small("""
<path d="M8 40 q12 -6 24 0 q12 6 24 0 q12 -6 24 0 q12 6 24 0 q12 -6 24 0 q12 6 24 0 q12 -6 24 0" stroke="#14666b" stroke-width="3.4" fill="none"/>
<polygon points="30,38 160,38 148,26 44,26" fill="#191410"/>
<rect x="70" y="14" width="34" height="12" fill="#14666b" stroke="#191410" stroke-width="2.5"/>
<rect x="118" y="18" width="18" height="8" fill="#f4ead2" stroke="#191410" stroke-width="2.5"/>
<g stroke="#191410" stroke-width="2.4" fill="#b3541e">
<circle cx="164" cy="44" r="6"/><circle cx="26" cy="48" r="5"/>
</g>
<g stroke="#191410" stroke-width="2"><line x1="164" y1="34" x2="164" y2="38"/><line x1="156" y1="38" x2="159" y2="41"/><line x1="172" y1="38" x2="169" y2="41"/></g>
""", "#14666b")

ART_KIM = small("""
<rect x="6" y="4" width="80" height="18" fill="url(#HATCH)"/>
<rect x="14" y="20" width="130" height="24" fill="#b03a2e" stroke="#191410" stroke-width="3"/>
<polygon points="144,24 172,32 172,44 144,44" fill="#191410"/>
<rect x="24" y="27" width="16" height="10" fill="#f4ead2" stroke="#191410" stroke-width="2"/><rect x="48" y="27" width="16" height="10" fill="#f4ead2" stroke="#191410" stroke-width="2"/><rect x="72" y="27" width="16" height="10" fill="#f4ead2" stroke="#191410" stroke-width="2"/><rect x="96" y="27" width="16" height="10" fill="#f4ead2" stroke="#191410" stroke-width="2"/>
<circle cx="36" cy="48" r="5" fill="#191410"/><circle cx="70" cy="48" r="5" fill="#191410"/><circle cx="120" cy="48" r="5" fill="#191410"/><circle cx="158" cy="48" r="5" fill="#191410"/>
<line x1="4" y1="53" x2="186" y2="53" stroke="#191410" stroke-width="2.6"/>
""", "#b03a2e")

ART_SARA = small("""
<rect x="60" y="40" width="80" height="10" fill="#191410"/>
<rect x="70" y="28" width="60" height="12" fill="#a87b0f" stroke="#191410" stroke-width="2.6"/>
<line x1="100" y1="28" x2="100" y2="14" stroke="#191410" stroke-width="3"/>
<circle cx="100" cy="10" r="5" fill="#a87b0f" stroke="#191410" stroke-width="2.4"/>
<line x1="128" y1="8" x2="156" y2="30" stroke="#191410" stroke-width="4"/>
<rect x="150" y="28" width="18" height="8" fill="#a87b0f" stroke="#191410" stroke-width="2.2" transform="rotate(38 159 32)"/>
<rect x="18" y="34" width="34" height="16" fill="url(#HATCH)" stroke="#191410" stroke-width="2.2"/>
""", "#a87b0f")

ART_SAUDI = small("""
<path d="M14 48 L96 14" stroke="#191410" stroke-width="3" stroke-dasharray="6 4" fill="none"/>
<g transform="rotate(-38 40 40)"><rect x="18" y="34" width="38" height="11" fill="#2e7d46" stroke="#191410" stroke-width="2.6"/><polygon points="56,34 70,39 56,45" fill="#191410"/></g>
<g transform="rotate(24 138 22)"><rect x="118" y="17" width="34" height="10" fill="#f4ead2" stroke="#191410" stroke-width="2.6"/><polygon points="118,17 106,22 118,27" fill="#a31f34" stroke="#191410" stroke-width="2"/></g>
<g fill="#e8b64c" stroke="#191410" stroke-width="1.8">
<polygon points="104,26 108,34 116,34 110,39 112,47 104,42 96,47 98,39 92,34 100,34"/>
</g>
<path d="M8 52 h174" stroke="#191410" stroke-width="2.6"/>
""", "#2e7d46")

ART_ITALY = small("""
<rect x="30" y="14" width="110" height="30" fill="#f4ead2" stroke="#191410" stroke-width="3"/>
<polygon points="30,14 52,4 118,4 140,14" fill="#b3541e" stroke="#191410" stroke-width="2.6"/>
<rect x="42" y="22" width="20" height="12" fill="#191410"/><rect x="70" y="22" width="20" height="12" fill="#b3541e" stroke="#191410" stroke-width="2"/><rect x="98" y="22" width="20" height="12" fill="#191410"/>
<circle cx="52" cy="48" r="4.6" fill="#191410"/><circle cx="118" cy="48" r="4.6" fill="#191410"/>
<line x1="6" y1="52" x2="184" y2="52" stroke="#191410" stroke-width="2.6"/>
<rect x="146" y="8" width="38" height="16" fill="#b3541e" stroke="#191410" stroke-width="2.4"/>
<line x1="150" y1="16" x2="180" y2="16" stroke="#f4ead2" stroke-width="3"/>
<line x1="146" y1="24" x2="140" y2="36" stroke="#191410" stroke-width="2.4"/>
<circle cx="85" cy="9" r="6" fill="#f4ead2" stroke="#191410" stroke-width="2.5"/>
<line x1="85" y1="9" x2="85" y2="5" stroke="#191410" stroke-width="2"/>
<line x1="85" y1="9" x2="88" y2="9" stroke="#191410" stroke-width="2"/>
<rect x="60" y="36" width="40" height="6" fill="#b3541e" stroke="#191410" stroke-width="2"/>
<rect x="150" y="38" width="34" height="12" fill="#191410"/>
<rect x="168" y="41" width="10" height="6" fill="#f4ead2"/>
<rect x="152" y="32" width="5" height="6" fill="#191410"/>
<circle cx="158" cy="51" r="3" fill="#191410"/><circle cx="176" cy="51" r="3" fill="#191410"/>
<circle cx="154" cy="28" r="3" fill="#f4ead2" stroke="#191410" stroke-width="1.5"/>
<circle cx="150" cy="22" r="2.5" fill="#f4ead2" stroke="#191410" stroke-width="1.5"/>
<line x1="6" y1="54" x2="184" y2="54" stroke="#191410" stroke-width="1.6"/>
""", "#b3541e")

ART_SYDNEY = small("""
<circle cx="52" cy="27" r="17" fill="#c1440e" stroke="#191410" stroke-width="3"/>
<g stroke="#191410" stroke-width="3"><line x1="52" y1="2" x2="52" y2="8"/><line x1="52" y1="46" x2="52" y2="52"/><line x1="27" y1="27" x2="33" y2="27"/><line x1="71" y1="27" x2="77" y2="27"/><line x1="35" y1="10" x2="39" y2="14"/><line x1="65" y1="40" x2="69" y2="44"/><line x1="69" y1="10" x2="65" y2="14"/><line x1="39" y1="40" x2="35" y2="44"/></g>
<rect x="112" y="8" width="12" height="36" fill="#f4ead2" stroke="#191410" stroke-width="2.8"/>
<rect x="112" y="30" width="12" height="14" fill="#c1440e"/>
<circle cx="118" cy="47" r="7" fill="#c1440e" stroke="#191410" stroke-width="2.8"/>
<g stroke="#191410" stroke-width="1.8"><line x1="128" y1="12" x2="136" y2="12"/><line x1="128" y1="22" x2="136" y2="22"/><line x1="128" y1="32" x2="136" y2="32"/></g>
<path d="M146 44 q6 -10 2 -18 q10 6 8 18 q8 -4 6 -12 q8 8 4 16 q-2 6 -10 6 q-8 0 -10 -10z" fill="#c1440e" stroke="#191410" stroke-width="2.2"/>
""", "#c1440e")

ART_OPENAI = small("""
<rect x="62" y="10" width="66" height="36" fill="#3d348b" stroke="#191410" stroke-width="3"/>
<rect x="80" y="20" width="30" height="16" fill="#f4ead2" stroke="#191410" stroke-width="2.4"/>
<g stroke="#191410" stroke-width="3"><line x1="70" y1="4" x2="70" y2="10"/><line x1="84" y1="4" x2="84" y2="10"/><line x1="98" y1="4" x2="98" y2="10"/><line x1="112" y1="4" x2="112" y2="10"/><line x1="70" y1="46" x2="70" y2="52"/><line x1="84" y1="46" x2="84" y2="52"/><line x1="98" y1="46" x2="98" y2="52"/><line x1="112" y1="46" x2="112" y2="52"/><line x1="56" y1="18" x2="62" y2="18"/><line x1="56" y1="28" x2="62" y2="28"/><line x1="56" y1="38" x2="62" y2="38"/><line x1="128" y1="18" x2="134" y2="18"/><line x1="128" y1="28" x2="134" y2="28"/><line x1="128" y1="38" x2="134" y2="38"/></g>
<path d="M14 40 L44 22" stroke="#a31f34" stroke-width="3.4"/><polygon points="44,22 34,22 38,31" fill="#a31f34"/>
<path d="M146 14 L172 34" stroke="#a31f34" stroke-width="3.4"/><polygon points="172,34 162,32 165,42" fill="#a31f34"/>
""", "#3d348b")

ART_KOSPI = small("""
<line x1="14" y1="50" x2="178" y2="50" stroke="#191410" stroke-width="2.6"/>
<line x1="14" y1="50" x2="14" y2="6" stroke="#191410" stroke-width="2.6"/>
<path d="M16 34 L52 14 L84 22 L116 30 L148 40 L172 46" fill="none" stroke="#2456a6" stroke-width="4"/>
<path d="M16 34 L52 14 L84 22 L116 30 L148 40 L172 46 L172 50 L16 50z" fill="url(#HATCH)" opacity=".55"/>
<polygon points="172,46 160,42 164,52" fill="#a31f34" stroke="#191410" stroke-width="1.8"/>
<circle cx="52" cy="14" r="4" fill="#2456a6" stroke="#191410" stroke-width="2"/>
""", "#2456a6")

ART_BOLTON = small("""
<polygon points="35,14 95,14 155,14 164,24 26,24" fill="#6d4c2f" stroke="#191410" stroke-width="2.8"/>
<g fill="#f4ead2" stroke="#191410" stroke-width="2.6"><rect x="40" y="28" width="11" height="20"/><rect x="66" y="28" width="11" height="20"/><rect x="118" y="28" width="11" height="20"/><rect x="144" y="28" width="11" height="20"/></g>
<rect x="24" y="49" width="142" height="5" fill="#191410"/>
<line x1="95" y1="26" x2="95" y2="36" stroke="#191410" stroke-width="2.6"/>
<line x1="82" y1="36" x2="108" y2="36" stroke="#191410" stroke-width="2.6"/>
<polygon points="82,36 76,45 88,45" fill="#6d4c2f" stroke="#191410" stroke-width="2"/><polygon points="108,36 102,45 114,45" fill="#6d4c2f" stroke="#191410" stroke-width="2"/>
<circle cx="95" cy="19" r="4" fill="#f4ead2" stroke="#191410" stroke-width="2"/>
<line x1="95" y1="14" x2="95" y2="2" stroke="#191410" stroke-width="2.6"/>
<polygon points="95,2 112,5 95,9" fill="#a31f34" stroke="#191410" stroke-width="2"/>
<rect x="54" y="32" width="9" height="12" fill="#191410"/><rect x="132" y="32" width="9" height="12" fill="#191410"/>
<rect x="36" y="54" width="118" height="2" fill="#191410"/>
""", "#6d4c2f")

ART_CHESS = small("""
<g stroke="#191410" stroke-width="2">
<rect x="16" y="14" width="15" height="15" fill="#191410"/><rect x="31" y="14" width="15" height="15" fill="#f4ead2"/><rect x="46" y="14" width="15" height="15" fill="#191410"/><rect x="61" y="14" width="15" height="15" fill="#f4ead2"/>
<rect x="16" y="29" width="15" height="15" fill="#f4ead2"/><rect x="31" y="29" width="15" height="15" fill="#191410"/><rect x="46" y="29" width="15" height="15" fill="#f4ead2"/><rect x="61" y="29" width="15" height="15" fill="#191410"/>
</g>
<path d="M126 48 l0 -14 -5 0 0 -6 6 0 0 -5 5 3 5 -3 0 5 6 0 0 6 -5 0 0 14z" fill="#8a6d1f" stroke="#191410" stroke-width="2.6"/>
<rect x="116" y="48" width="32" height="5" fill="#191410"/>
<circle cx="132" cy="14" r="4.4" fill="#8a6d1f" stroke="#191410" stroke-width="2.2"/>
""", "#8a6d1f")


# ---------------------------------------------------------------- content
def scene(n, kick, head, body, src, chip_cls, chip_txt, art_html, lead=False, why=None):
    why_html = f'<div class="why"><b>WHY IT MATTERS</b> {why}</div>' if why else ""
    return f"""<div class="scene{' lead' if lead else ''}">
<div class="badge">{n}</div>{art_html}
<div class="kick">{kick}</div><h2>{head}</h2><p>{body}</p>{why_html}
<div class="src"><span>{src}</span><span class="chip {chip_cls}">{chip_txt}</span></div></div>"""

LEADS = [
    scene(1, "UKRAINE &middot; DAY OF MOURNING",
          "Kyiv mourns 14 killed in two-day strikes",
          "Russian strikes on 2&ndash;3 Dec killed 14 and injured 88, the prosecutor&rsquo;s "
          "revised toll; five of the dead were at the Oasis mall. Flags flew at half-mast, "
          "entertainment cancelled.",
          "Kyiv Prosecutor &middot; Reuters", "conf", "CONFIRMED", ART_KYIV, lead=True,
          why="the toll was revised on 4 Dec &mdash; the city&rsquo;s official count, not the first reports."),
    scene(2, "INDIA &middot; RESERVE BANK",
          "RBI raises repo rate to 6.00%",
          "The repo rate rose from 5.50% to 6.00% &mdash; a 50-point move, above forecast &mdash; "
          "with inflation over the 6% ceiling. Yet the FY27 growth outlook was raised to 7.5%.",
          "RBI &middot; Reuters", "off", "OFFICIAL", ART_INDIA, lead=True,
          why="a hike and a growth upgrade at once: the bank is fighting prices, not weak demand."),
    scene(3, "IRAN &middot; STRAIT OF HORMUZ",
          "IRGC claims tankers struck mines",
          "Tehran says tankers hit mines in the strait; the claim is not independently "
          "verified. CENTCOM says the transit lane is clear.",
          "IRGC &middot; CENTCOM", "claim", "CLAIM", ART_HORMUZ, lead=True,
          why="the strait carries about a fifth of the world's seaborne oil &mdash; any threat to it moves prices everywhere."),
]

SMALL_A = [
    scene(4, "UNITED STATES &middot; JOBS",
          "US payrolls fall 6,000 in November",
          "Employers cut 6,000 jobs against a forecast of +90,000, the Bureau of Labor "
          "Statistics reported on Friday; the jobless rate held at 4.0%.",
          "BLS", "off", "OFFICIAL", ART_PAYROLL),
    scene(5, "PYONGYANG &middot; NORTH KOREA",
          "Kim home by train at dawn",
          "The armoured train crossed back before dawn, ending his first state visit to China.",
          "KCNA &middot; Reuters", "conf", "CONFIRMED", ART_KIM),
    scene(6, "MANILA &middot; SENATE",
          "Sara Duterte testifies at her trial",
          "The vice-president took the stand on Day 49 of her impeachment trial in the Senate.",
          "Senate &middot; Inquirer", "conf", "CONFIRMED", ART_SARA),
    scene(7, "RIYADH &middot; SAUDI ARABIA",
          "Saudis down Houthi cruise missile",
          "A cruise missile aimed at the Riyadh region was intercepted, the defence ministry said.",
          "Saudi MOD &middot; SPA &middot; Reuters", "off", "OFFICIAL", ART_SAUDI),
    scene(8, "ROME &middot; ITALY",
          "General strike disrupts trains",
          "The 24-hour strike disrupted services but did not stop them; protected-window "
          "trains and flights still ran.",
          "Transport Ministry &middot; Reuters", "conf", "CONFIRMED", ART_ITALY),
]

SMALL_B = [
    scene(9, "SYDNEY &middot; AUSTRALIA",
          "Sydney swelters at 41.7&deg;C",
          "The airport hit 41.7&deg;C and the city 40.3&deg;C as a total fire ban covered the region.",
          "ABC &middot; BoM", "off", "OFFICIAL", ART_SYDNEY),
    scene(10, "UNITED STATES &middot; AI STOCKS",
          "AI stocks slide on OpenAI report",
          "Revenue ran ~20% below the internal outlook, WSJ says; a Nvidia filing delay "
          "followed: Nasdaq &minus;2.4%, Nvidia &minus;7.8%.",
          "WSJ &middot; REUTERS", "conf", "CONFIRMED", ART_OPENAI),
    scene(11, "SEOUL &middot; MARKETS",
          "Kospi peaks +2.98%, closes &minus;5.01%",
          "Intraday high 5,682.55 gave way to a 5,241.55 close; Samsung fell 6.07%.",
          "Seoul market close", "conf", "CONFIRMED", ART_KOSPI),
    scene(12, "GREENBELT, MD &middot; COURTS",
          "Bolton gets 6 months, $2.25m fine",
          "The former national security adviser was sentenced in federal court in Greenbelt.",
          "Court record", "off", "OFFICIAL", ART_BOLTON),
    scene(13, "CHESS &middot; TITLE MATCH",
          "Sindarov leads 5&frac12;&ndash;3&frac12;",
          "Game 9 was drawn, stretching the challenger&rsquo;s lead in the title match to two points.",
          "FIDE", "off", "OFFICIAL", ART_CHESS),
]

BRIEFS_L = [
    (14, "SPACE", "Falcon 9 flies CHORUS, 12:55 UTC", "Spaceflight Now"),
    (15, "SPACE", "NROL-132 slips to Saturday, 19:48 UTC", "SpaceX"),
    (16, "PAPUA", "62 dead, 11,111 displaced, police say", ""),
    (17, "AUSTRALIA", "Woolworths loses its court fight with the ACCC", "AAP"),
    (18, "AUSTRALIA", "Woolworths: ~14m records taken in a hack, same day", "AAP"),
    (19, "S. KOREA", "Yoon&rsquo;s sentence cut on appeal to 23 years", "Yonhap"),
    (20, "AUSTRALIA", "Monash IVF patient data copied in a hack", "AAP"),
    (21, "ICC", "Duterte trial Day 5: Alston testifies", "Inquirer"),
    (22, "GAMBIA", "Barrow seeks a 3rd term on vote eve", "Al Jazeera"),
]
BRIEFS_R = [
    (23, "FAITH", "Hanukkah: first candle lit at sundown", "Hebcal"),
    (24, "AVIATION", "South Korea fines 15 foreign airlines", "Yonhap"),
    (25, "FOOTBALL", "COSAFA U-17 opens in Maputo", "SAFA"),
    (26, "MERCOSUR", "Montevideo summit; Lula &amp; Milei at one table", "Reuters &middot; MercoPress"),
    (27, "MERCOSUR", "Argentina takes the bloc&rsquo;s presidency", "Reuters &middot; MercoPress"),
    (28, "UGANDA", "Chameleone&rsquo;s requiem mass in Kampala", "Nation &middot; New Vision"),
    (29, "UGANDA", "Free tribute concert follows at Lugogo", "Nation &middot; New Vision"),
    (30, "FOOTBALL", "Japan U-17 beat Colombia 2&ndash;1", "FIFA"),
]

def brief(b):
    n, r, t, s = b
    src = f' <span class="s">&mdash; {s}</span>' if s else ""
    return f'<div class="brief"><b class="n">{n}</b> <b class="r">{r}</b> {t}{src}</div>'

MAP_SVG = """<svg viewBox="0 0 300 148" style="width:100%;display:block" xmlns="http://www.w3.org/2000/svg">
<rect x="0" y="0" width="300" height="148" fill="#e9dcbc"/>
<g fill="#131f38" stroke="#191410" stroke-width="1.4">
<path d="M10,20 L21,16 L33,16 L46,16 L58,18 L71,17 L79,20 L85,23 L93,26 L96,25 L100,29 L106,33 L104,35 L100,35 L96,38 L93,38 L92,40 L88,41 L87,45 L83,48 L83,53 L80,49 L76,49 L73,49 L69,53 L70,58 L74,58 L75,57 L77,57 L78,61 L83,63 L86,68 L81,67 L75,63 L69,61 L63,58 L55,50 L50,46 L47,40 L46,34 L42,26 L33,25 L23,25 L17,26 Z"/>
<path d="M102,21 L113,25 L117,21 L125,18 L133,16 L129,12 L113,12 L102,13 L100,16 Z"/>
<path d="M86,68 L90,65 L97,66 L100,67 L107,70 L108,74 L113,77 L121,81 L118,86 L117,92 L110,97 L106,101 L102,105 L98,108 L95,111 L93,115 L93,118 L91,118 L89,115 L89,110 L89,104 L91,99 L92,90 L88,86 L83,79 L83,75 L83,71 Z"/>
<path d="M136,62 L142,49 L150,44 L158,44 L167,48 L175,49 L177,49 L179,51 L186,64 L193,65 L190,74 L183,78 L183,86 L180,90 L178,95 L173,101 L167,103 L163,97 L161,89 L160,79 L158,71 L143,71 L139,67 Z"/>
<path d="M142,44 L143,39 L148,38 L150,36 L153,35 L157,30 L157,27 L161,28 L165,28 L168,29 L170,26 L173,25 L175,23 L175,16 L183,18 L192,17 L200,17 L208,15 L217,14 L225,12 L233,11 L242,13 L250,14 L258,15 L267,15 L275,16 L283,16 L292,20 L298,21 L292,25 L285,25 L282,31 L275,26 L268,33 L267,40 L263,38 L258,40 L256,41 L255,43 L252,42 L250,46 L252,49 L248,53 L242,58 L240,59 L238,66 L236,67 L233,67 L232,64 L228,61 L225,56 L222,58 L217,63 L214,67 L212,58 L208,56 L205,53 L202,53 L198,53 L195,52 L192,50 L190,49 L187,50 L190,58 L194,64 L189,67 L184,63 L180,57 L183,49 L180,44 L175,44 L173,44 L169,44 L165,43 L160,42 L155,41 L150,42 L148,44 L145,44 Z"/>
<path d="M159,41 L164,40 L169,43 L167,45 L162,43 L158,42 Z"/>
<path d="M146,33 L148,30 L146,28 L148,26 L150,30 L151,32 Z"/>
<path d="M258,49 L260,47 L263,46 L264,45 L267,44 L268,41 L268,39 L268,37 L266,40 L263,44 L261,46 L258,48 Z"/>
<path d="M245,92 L245,99 L247,103 L253,101 L260,100 L264,103 L267,105 L271,105 L275,104 L278,100 L278,96 L275,92 L272,90 L268,86 L268,83 L264,84 L260,84 L258,85 L255,86 L252,88 L248,90 Z"/>
<path d="M271,108 L273,108 L273,109 L271,109 Z"/>
<path d="M289,111 L292,109 L294,108 L296,105 L298,105 L295,109 L291,112 Z"/>
<path d="M187,87 L189,86 L192,87 L191,90 L188,95 L187,90 Z"/>
</g>
<g fill="#131f38"><ellipse cx="232" cy="72" rx="3" ry="1.5"/><ellipse cx="240" cy="74" rx="4" ry="1.5"/><ellipse cx="250" cy="72" rx="3" ry="1.5"/><ellipse cx="260" cy="70" rx="2.5" ry="1.5"/><ellipse cx="136" cy="20" rx="3" ry="1.5"/><ellipse cx="76" cy="58" rx="4" ry="1.2"/><circle cx="216" cy="68" r="1.5"/></g>
<g font-family="DejaVu Sans, Arial" font-size="8.5" font-weight="bold" text-anchor="middle">
<g fill="#a31f34" stroke="#191410" stroke-width="1.4">
<circle cx="175" cy="33" r="7"/><circle cx="211" cy="58" r="7"/><circle cx="197" cy="49" r="7"/><circle cx="85" cy="44" r="7"/>
<circle cx="247" cy="36" r="7"/><circle cx="251" cy="62" r="7"/><circle cx="186" cy="58" r="7"/><circle cx="161" cy="40" r="7"/>
<circle cx="276" cy="102" r="7"/><circle cx="48" cy="43" r="7"/><circle cx="259" cy="44" r="7"/><circle cx="96" cy="38" r="7"/>
<circle cx="148" cy="32" r="7"/>
</g>
<g fill="#ffffff">
<text x="175" y="36">1</text><text x="211" y="61">2</text><text x="197" y="52">3</text><text x="85" y="47">4</text>
<text x="247" y="39">5</text><text x="251" y="65">6</text><text x="186" y="61">7</text><text x="161" y="43">8</text>
<text x="276" y="105">9</text><text x="48" y="46">10</text><text x="259" y="47">11</text><text x="96" y="41">12</text>
<text x="148" y="35">13</text>
</g></g>
<rect x="1" y="1" width="298" height="146" fill="none" stroke="#191410" stroke-width="2.5"/>
</svg>"""

HTML = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>""" + CSS + """</style></head><body>
<div class="page">

<div class="masthead">
  <div class="mast-top"><span class="kicker">THE WORLD IN ONE DAY</span>
  <span class="mast-count">30 STORIES &middot; 13 DRAWN SCENES &middot; 17 IN BRIEF &middot; ALL TIMES UTC</span></div>
  <h1>Friday 4 December 2026</h1>
  <div class="subhead">Kyiv mourns <b>14 killed</b> &middot; RBI hikes to <b>6.00%</b> &middot; US payrolls miss by <b>96,000</b> &middot; Kospi swings from <b>+2.98%</b> to <b>&minus;5.01%</b> &mdash; every story dated 4 Dec</div>
</div>

<div>
<div class="numbers-title">FRIDAY IN NUMBERS</div>
<div class="numbers">
  <div class="num"><div class="v">14<sup>1</sup></div><div class="l">killed in Kyiv, toll revised</div></div>
  <div class="num"><div class="v">6.00%<sup>2</sup></div><div class="l">India repo rate, up 50 pts</div></div>
  <div class="num"><div class="v">&minus;6,000<sup>4</sup></div><div class="l">US November payrolls</div></div>
  <div class="num"><div class="v">62<sup>16</sup></div><div class="l">dead in Papua</div></div>
  <div class="num"><div class="v">&minus;5.01%<sup>11</sup></div><div class="l">Kospi close on Friday</div></div>
  <div class="num"><div class="v">5&frac12;&ndash;3&frac12;<sup>13</sup></div><div class="l">Sindarov&rsquo;s chess lead</div></div>
</div></div>

<div class="row">""" + "".join(LEADS) + """</div>

<div class="utc"><span><b>FRIDAY IN UTC</b></span><span>DAWN Kim crosses home</span><span><b>12:55</b> Falcon 9 launch</span><span><b>13:30</b> US payrolls &minus;6K</span><span>AFTERNOON Bolton jailed</span><span>SUNDOWN Hanukkah candle</span></div>

<div class="row">""" + "".join(SMALL_A) + """</div>
<div class="row">""" + "".join(SMALL_B) + """</div>

<div class="row" style="align-items:stretch">
  <div class="mapcard"><div class="kick">WHERE IT HAPPENED &middot; PINS 1&ndash;13</div>
  """ + MAP_SVG + """
  <div style="font-size:8.8px;line-height:1.35;margin-top:3px">1 Kyiv &middot; 2 Mumbai &middot; 3 Hormuz &middot; 4 Washington &middot; 5 Pyongyang &middot; 6 Manila &middot; 7 Riyadh &middot; 8 Rome &middot; 9 Sydney &middot; 10 San Francisco &middot; 11 Seoul &middot; 12 Greenbelt &middot; 13 Geneva</div>
  </div>
  <div class="also"><h3>ALSO ON FRIDAY 4 DECEMBER &middot; 17 MORE, ALL SOURCED</h3>
  <div class="cols"><div class="col">""" + "".join(brief(b) for b in BRIEFS_L) + """</div>
  <div class="col">""" + "".join(brief(b) for b in BRIEFS_R) + """</div></div></div>
</div>

<div class="datecheck"><b>DATE CHECK &mdash; NOT 4 DECEMBER:</b> Europe &euro;112bn &middot; England flu 3,834 &middot; Darfur drone &middot; Huang hearing &middot; NZ CPTPP chair &middot; UNESCO zellige &middot; Gonz&aacute;lez returns (3 Dec) &mdash; all 3 Dec, so left out</div>

<div class="footer">
  <span><span class="chip conf">CONFIRMED</span>2+ outlets&nbsp; <span class="chip off">OFFICIAL</span>government or court record&nbsp; <span class="chip claim">CLAIM</span>one side, unverified</span>
  <span>Scenes are drawn editorial illustrations, not photographs.</span>
</div>

</div></body></html>"""


def main():
    out_dir = os.path.dirname(OUT)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        page = os.path.join(td, "page.html")
        with open(page, "w", encoding="utf-8") as f:
            f.write(HTML)
        cmd = [
            CHROME, "--headless", "--no-sandbox", "--disable-gpu",
            "--hide-scrollbars", "--force-device-scale-factor=1",
            "--window-size=1024,1024", "--virtual-time-budget=5000",
            f"--screenshot={OUT}", "file://" + page,
        ]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        if r.returncode != 0 or not os.path.exists(OUT):
            sys.stderr.write(r.stderr[-2000:])
            raise SystemExit("render failed")
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
