"""Design system: palette, type, windows. Panels never use filters, only transforms and opacity."""
import html

W = 900
C = dict(panel="#0d1326", panel2="#131b36", border="#232f55", text="#e6ecff", mute="#8a97bd",
         dim="#4b5780", cyan="#22d3ee", violet="#a78bfa", pink="#f472b6", amber="#fbbf24",
         green="#34d399", red="#fb7185", blue="#60a5fa")
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
SANS = "-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif"

CSS = """
@keyframes fi{from{opacity:0;transform:translateY(5px)}to{opacity:1;transform:none}}
@keyframes blink{50%{opacity:0}}
@keyframes flow{to{stroke-dashoffset:-32}}
@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}
@keyframes rise{from{transform:scaleY(0)}to{transform:scaleY(1)}}
@keyframes draw{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.3}}
@keyframes eq{0%,100%{transform:scaleY(.2)}50%{transform:scaleY(1)}}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes sweep{from{transform:translateX(-120px)}to{transform:translateX(300px)}}
.fi{animation:fi .6s ease both}
.bl{animation:blink 1.1s steps(1) infinite}
.gr{transform-box:fill-box;transform-origin:left center;animation:grow 1.1s cubic-bezier(.2,.8,.2,1) both}
.ri{transform-box:fill-box;transform-origin:center bottom;animation:rise .9s cubic-bezier(.2,.8,.2,1) both}
.dr{stroke-dasharray:1;animation:draw 2.2s ease both}
.pu{animation:pulse 2s ease-in-out infinite}
.eq{transform-box:fill-box;transform-origin:center bottom;animation:eq 1.3s ease-in-out infinite}
.fl{stroke-dasharray:4 12;animation:flow 1.5s linear infinite}
.sp{transform-box:fill-box;transform-origin:center;animation:spin 40s linear infinite}
.sw{animation:sweep 3.2s ease-in-out infinite}
@keyframes bob{50%{transform:translateY(-6px)}}
@keyframes zz{from{opacity:0;transform:translate(0,0)}30%{opacity:1}to{opacity:0;transform:translate(14px,-26px)}}
@keyframes blk{0%,92%,100%{transform:scaleY(1)}95%{transform:scaleY(.1)}}
@keyframes trav{from{transform:translateX(0)}to{transform:translateX(780px)}}
.orb{transform-box:view-box;animation:spin 30s linear infinite}
.bob{animation:bob 2.2s ease-in-out infinite}
.zz{animation:zz 2.6s ease-in infinite}
.blk{transform-box:fill-box;transform-origin:center;animation:blk 4s infinite}
.tv{animation:trav 5s ease-in-out infinite alternate}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
"""

DEFS = (
    '<linearGradient id="g1" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#22d3ee"/><stop offset="1" stop-color="#a78bfa"/></linearGradient>'
    '<linearGradient id="g2" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#a78bfa"/><stop offset="1" stop-color="#f472b6"/></linearGradient>'
    '<linearGradient id="g3" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#22d3ee" stop-opacity=".35"/><stop offset="1" stop-color="#22d3ee" stop-opacity="0"/></linearGradient>'
)


def esc(s):
    return html.escape(str(s), quote=True)


def svg(w, h, body, defs="", css=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">'
            f'<defs>{DEFS}{defs}</defs><style>{CSS}{css}</style>{body}</svg>')


def T(x, y, s, size=13, fill=None, font="m", anchor="start", weight="400", delay=None, cls="", extra=""):
    fam = MONO if font == "m" else SANS
    c = cls
    st = ""
    if delay is not None:
        c = (c + " fi").strip()
        st = f' style="animation-delay:{delay}s"'
    ca = f' class="{c}"' if c else ""
    return (f'<text x="{x}" y="{y}" font-family="{fam}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill or C["text"]}" text-anchor="{anchor}"{ca}{st}{extra}>{esc(s)}</text>')


def window(x, y, w, h, title=""):
    s = f'<rect x="{x+.5}" y="{y+.5}" width="{w-1}" height="{h-1}" rx="14" fill="{C["panel"]}" stroke="{C["border"]}"/>'
    s += f'<path d="M{x+.5} {y+38.5}H{x+w-.5}" stroke="{C["border"]}"/>'
    for i, col in enumerate((C["red"], C["amber"], C["green"])):
        s += f'<circle cx="{x+22+i*18}" cy="{y+19}" r="5" fill="{col}" opacity=".85"/>'
    if title:
        s += T(x + 86, y + 23, title, 12, C["mute"])
    return s


def wrap(s, n, max_lines=2):
    words, lines, cur = s.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 <= n:
            cur = (cur + " " + w).strip()
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = lines[-1][: max(0, n - 1)].rstrip() + "…"
    return lines
