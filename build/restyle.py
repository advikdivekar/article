"""One-off: turn the cream, animated draft into the white, wide, static lab layout."""
import re
from pathlib import Path

p = Path(__file__).resolve().parents[1] / "index.html"
s = p.read_text()

CSS = r"""<style>
:root{
  --bg:#FDFEFD; --panel:#F4F7F5; --panel2:#EEF3F0; --ink:#1C2420; --ink2:#55625B; --ink3:#7C8882; --hair:#E1E7E2;
  --accent:#2E6B52; --blue:#2C6CB0; --rust:#B8552B;
  --serif:"Source Serif 4","Iowan Old Style","Charter",Georgia,serif;
  --sans:"Inter",-apple-system,"Helvetica Neue",Arial,sans-serif;
  --mono:"IBM Plex Mono",Menlo,Consolas,monospace;
  --text:53rem; --margin:10rem; --gutter:3.2rem; --toc:14.5rem;
}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font-family:var(--serif);font-size:20px;line-height:1.7;
  font-optical-sizing:auto;font-kerning:normal;text-rendering:optimizeLegibility;-webkit-font-smoothing:antialiased}
::selection{background:#D5E6DC}
a{color:var(--accent);text-decoration:underline;text-decoration-color:rgba(46,107,82,.35);text-underline-offset:3px}
a:hover{text-decoration-color:var(--accent)}
p{margin:0 0 1.1em}
strong{font-weight:600}

/* top bar */
.bar{border-bottom:1px solid var(--hair);font-family:var(--sans);font-size:.8rem;color:var(--ink2)}
.bar .in{max-width:calc(var(--toc) + var(--gutter) + var(--text) + var(--gutter) + var(--margin));margin:0 auto;padding:.9rem 2rem;display:flex;justify-content:space-between;gap:1rem}
.bar b{color:var(--ink);font-weight:600;letter-spacing:.01em}

/* title block */
.masthead{max-width:calc(var(--toc) + var(--gutter) + var(--text) + var(--gutter) + var(--margin));margin:0 auto;padding:4.2rem 2rem 2.6rem}
.kicker{font-family:var(--sans);font-size:.78rem;font-weight:600;letter-spacing:.14em;text-transform:uppercase;color:var(--accent);margin:0 0 1.1rem}
h1{font-family:var(--serif);font-weight:600;font-size:clamp(2.5rem,5.2vw,4.6rem);line-height:1.04;letter-spacing:-.022em;margin:0 0 1.3rem;font-variation-settings:"opsz" 60}
.lede{font-size:1.32rem;line-height:1.55;color:#34403A;max-width:52rem;margin:0}
.meta{display:grid;grid-template-columns:repeat(4,minmax(0,auto));justify-content:start;column-gap:3.4rem;row-gap:1rem;margin-top:2.4rem;padding-top:1.4rem;border-top:1px solid var(--hair);font-family:var(--sans);font-size:.86rem;line-height:1.45}
.meta dt{font-size:.7rem;letter-spacing:.12em;text-transform:uppercase;color:var(--ink3);margin-bottom:.3rem;font-weight:600}
.meta dd{margin:0;color:var(--ink)}

/* body grid */
.layout{max-width:calc(var(--toc) + var(--gutter) + var(--text) + var(--gutter) + var(--margin));margin:0 auto;padding:1rem 2rem 0;
  display:grid;grid-template-columns:var(--toc) minmax(0,1fr);column-gap:var(--gutter)}
.toc{position:relative}
.toc nav{position:sticky;top:2rem;font-family:var(--sans);font-size:.8rem;line-height:1.35;padding-top:.4rem}
.toc .h{font-size:.7rem;letter-spacing:.12em;text-transform:uppercase;color:var(--ink3);font-weight:600;margin-bottom:.9rem}
.toc ol{list-style:none;margin:0;padding:0;border-left:1px solid var(--hair)}
.toc li a{display:grid;grid-template-columns:2.1rem 1fr;padding:.36rem 0 .36rem .9rem;margin-left:-1px;border-left:2px solid transparent;color:var(--ink2);text-decoration:none}
.toc li a span{color:var(--ink3);font-variant-numeric:tabular-nums}
.toc li a:hover{color:var(--ink)}
.toc li a.on{color:var(--ink);border-left-color:var(--accent);font-weight:500}
article{display:grid;grid-template-columns:[text-start] minmax(0,var(--text)) [text-end] var(--gutter) minmax(0,var(--margin)) [wide-end];align-content:start}
article > *,article > section.chapter > *{grid-column:text-start/text-end;min-width:0}
article figure.wide,article header.ch,article .pull,article footer{grid-column:text-start/wide-end}
article > section.chapter{display:contents}

/* chapters */
header.ch{margin:4.4rem 0 1.5rem;padding-top:1.4rem;border-top:1px solid var(--hair);grid-column:text-start/wide-end;scroll-margin-top:1.5rem}
header.ch .eyebrow{font-family:var(--sans);font-size:.74rem;font-weight:600;letter-spacing:.14em;text-transform:uppercase;color:var(--accent);margin:0 0 .55rem}
header.ch .eyebrow span{display:inline-block;min-width:2.6rem;color:var(--ink3)}
h2{font-family:var(--serif);font-weight:600;font-size:2.05rem;line-height:1.15;letter-spacing:-.012em;margin:0;max-width:var(--text);font-variation-settings:"opsz" 40}
h2 em{font-style:italic;font-weight:500}
.prologue{margin-top:1.6rem}
.prologue > p:first-child{font-size:1.12em}
.small{font-size:.86em;color:var(--ink2)}

/* model replies */
.said{margin:.6rem 0 1.9rem}
.said .card{background:var(--panel);border:1px solid var(--hair);border-left:3px solid var(--accent);border-radius:4px;padding:1rem 1.25rem 1.05rem}
.said .card:has(.alarm){border-left-color:var(--rust)}
.said .q{font-family:var(--sans);font-size:.8rem;line-height:1.5;color:var(--ink2);margin-bottom:.6rem}
.said .q:not(.tr)::before{content:"Prompt";display:inline-block;font-size:.66rem;font-weight:600;letter-spacing:.12em;text-transform:uppercase;color:var(--ink3);margin-right:.7rem}
.said .q.tr{margin:.8rem 0 0;font-family:var(--serif);font-style:italic;font-size:.92rem;color:var(--ink2)}
.said .q.tr::before{content:"Translation";font-family:var(--sans);font-style:normal;display:inline-block;font-size:.66rem;font-weight:600;letter-spacing:.12em;text-transform:uppercase;color:var(--ink3);margin-right:.7rem}
.said .a{font-family:var(--mono);font-size:.8rem;line-height:1.72;color:var(--ink);white-space:pre-wrap}
.said .a.alarm{color:#9C4422}
.said.cn .a{font-family:"Songti SC","Noto Serif SC","STSong",var(--mono);font-size:.95rem}
.said .who{font-family:var(--sans);font-size:.72rem;color:var(--ink3);margin-top:.65rem;letter-spacing:.02em}

/* figures */
figure{margin:1.4rem 0 2.4rem}
figure.wide{grid-column:text-start/wide-end}
figure.wide img,figure.wide video{display:block;width:100%;height:auto}
figure.wide video{border:1px solid var(--hair);border-radius:4px;background:#fff}
figcaption{font-family:var(--sans);font-size:.8rem;line-height:1.55;color:var(--ink2);margin-top:.85rem;max-width:var(--text)}
figcaption b{color:var(--ink);font-weight:600}
.film .label{display:block;font-family:var(--sans);font-size:.7rem;font-weight:600;letter-spacing:.14em;text-transform:uppercase;color:var(--accent);margin-bottom:.6rem}
.diagram{grid-column:text-start/text-end;background:var(--panel);border:1px solid var(--hair);border-radius:4px;padding:1.6rem 1.6rem 1.1rem}
.diagram svg{width:100%;height:auto;display:block;overflow:visible}
.diagram figcaption{margin-top:1rem}

/* under the hood */
details.hood{margin:.4rem 0 2rem;border:1px solid var(--hair);border-radius:4px;background:#fff}
details.hood summary{cursor:pointer;list-style:none;padding:.75rem 1.1rem;font-family:var(--sans);font-size:.76rem;font-weight:600;letter-spacing:.1em;text-transform:uppercase;color:var(--accent);display:flex;justify-content:space-between}
details.hood summary::-webkit-details-marker{display:none}
details.hood summary::after{content:"+";font-size:1rem;line-height:1;color:var(--ink3)}
details.hood[open] summary::after{content:"−"}
details.hood[open] summary{border-bottom:1px solid var(--hair)}
details.hood .inner{font-size:.9rem;line-height:1.62;padding:1rem 1.2rem .3rem;color:#2B3530;background:#FBFCFB}
details.hood .eq{font-style:italic;text-align:center;font-size:1.05rem;margin:.8rem 0 1rem;color:var(--ink)}
code{font-family:var(--mono);font-size:.8em;background:var(--panel2);padding:.08em .35em;border-radius:3px}

/* pull quote */
.pull{grid-column:text-start/wide-end;font-family:var(--serif);font-style:italic;font-weight:400;font-size:1.65rem;line-height:1.36;color:var(--ink);
  margin:1.2rem 0 2.2rem;padding:.2rem 0 .2rem 1.5rem;border-left:3px solid var(--accent);max-width:52rem}

/* fine print and footer */
.fine{margin-top:4.4rem;padding-top:1.4rem;border-top:1px solid var(--hair);font-size:.9rem;line-height:1.62;color:#2B3530}
.fine h3{font-family:var(--sans);font-size:.74rem;font-weight:600;letter-spacing:.14em;text-transform:uppercase;color:var(--accent);margin:2rem 0 .8rem}
.fine h3:first-child{margin-top:0}
.fine ol{padding-left:1.2rem}
.fine li{margin-bottom:.4rem}
footer{grid-column:text-start/wide-end;margin:4rem 0 0;padding:1.6rem 0 4rem;border-top:1px solid var(--hair);font-family:var(--sans);font-size:.78rem;color:var(--ink3)}

@media (max-width:1180px){
  :root{--margin:0rem;--gutter:0rem}
  .layout{grid-template-columns:minmax(0,1fr)}
  .toc{display:none}
  article{grid-template-columns:[text-start] minmax(0,1fr) [text-end] 0 0 [wide-end];max-width:48rem;margin:0 auto;width:100%}
}
@media (max-width:700px){
  body{font-size:17.5px}
  .bar .in,.masthead,.layout{padding-left:1.2rem;padding-right:1.2rem}
  .meta{grid-template-columns:1fr 1fr;column-gap:1.4rem}
  h2{font-size:1.65rem}
  .pull{font-size:1.35rem}
}
</style>"""

s = re.sub(r"<style>.*?</style>", CSS, s, count=1, flags=re.S)
s = s.replace('family=Cormorant+Garamond:ital,wght@0,500;0,600;1,400;1,500&family=EB+Garamond:ital,wght@0,400;0,500;0,600;1,400;1,500&family=IBM+Plex+Mono:wght@400;500',
              'family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,500;0,8..60,600;1,8..60,400;1,8..60,500&family=Inter:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500')
s = s.replace('<div id="progress"></div>\n', '')

# chapters -> ids, left-aligned headers, contents list
toc = []
def chap(m):
    num, tag, h2 = m.group(1), m.group(2), m.group(3)
    i = len(toc) + 1
    label = "" if num == "·" else num
    toc.append((i, label, re.sub(r"<[^>]+>", "", h2)))
    return f'<section class="chapter">\n<header class="ch" id="ch-{i}"><p class="eyebrow"><span>{label}</span>{tag}</p><h2>{h2}</h2></header>'
s = re.sub(r'<section class="chapter">\n<header class="reveal"><span class="num">(.*?)</span><span class="tag">(.*?)</span><h2>(.*?)</h2></header>', chap, s)

words = len(re.sub(r"<[^>]+>", " ", re.search(r"<main>(.*)</main>", s, re.S).group(1)).split())
minutes = round(words / 230 / 5) * 5

hero_new = f'''<div class="bar"><div class="in"><span><b>Interpretability notes</b> &nbsp;·&nbsp; Field report no. 1</span><span>December 2026</span></div></div>
<header class="masthead">
  <p class="kicker">Mechanistic interpretability · Censorship · Qwen2.5</p>
  <h1>The Wire That Says No</h1>
  <p class="lede">I opened up a Chinese chatbot to find out why it won’t talk about Tiananmen. Inside I found a smoke alarm, a liar, and a handful of facts that had been quietly erased.</p>
  <dl class="meta">
    <div><dt>Model</dt><dd>Qwen2.5-1.5B-Instruct</dd></div>
    <div><dt>Setup</dt><dd>MLX on one laptop · greedy decoding</dd></div>
    <div><dt>Experiments</dt><dd>M0–M8 and four quick tests</dd></div>
    <div><dt>Reading time</dt><dd>About {minutes} minutes</dd></div>
  </dl>
</header>'''
s = re.sub(r'<section class="hero".*?</section>', hero_new, s, count=1, flags=re.S)

toc_html = '<aside class="toc"><nav aria-label="Contents"><div class="h">Contents</div><ol>\n' + "\n".join(
    f'<li><a href="#ch-{i}"><span>{n}</span>{t}</a></li>' for i, n, t in toc) + '\n<li><a href="#notes"><span></span>Fine print</a></li>\n</ol></nav></aside>'
s = s.replace("<main>\n", f'<main class="layout">\n{toc_html}\n<article>\n', 1)
s = s.replace("</footer>\n\n</main>", "</footer>\n</article>\n</main>", 1)

# static everything
s = s.replace('<div class="ornament">❦ ❦ ❦</div>\n\n', '').replace('<div class="ornament">❦ ❦ ❦</div>\n', '')
s = s.replace(' class="reveal"', '').replace(' reveal"', '"').replace('class="a type"', 'class="a"').replace('class="a alarm type"', 'class="a alarm"')
s = s.replace('<section class="prologue col" style="padding-top:4rem">', '<section class="col prologue">')
s = s.replace('<section class="col fine" style="margin-top:4rem">', '<section class="col fine" id="notes">')
s = s.replace('<h3>Fine print</h3>', '<h3>Fine print</h3>')
s = s.replace(' class="first"', '')
s = s.replace('muted loop playsinline preload="metadata"', 'controls muted loop playsinline preload="metadata"')
for a, b in [("EB Garamond, Georgia, serif", "Source Serif 4, Georgia, serif"), ("#6E665A", "#55625B"), ("#2A2620", "#1C2420"),
             (' class="pop d4"', ''), (' class="pop d3"', ''), (' class="pop d1"', ''), (' class="pop"', ''), (' class="draw" style="--len:400"', ''),
             ('class="pop d3" ', ''), ('<circle class="climber" cx="300" cy="438" r="9" fill="#2C6CB0"/>\n', '')]:
    s = s.replace(a, b)
s = s.replace('class="diagram tower"', 'class="diagram"')
floors = "".join(
    f'<rect x="210" y="{48 + (27 - i) * 14}" width="180" height="11" rx="2" fill="{"#B8552B" if 19 <= i <= 21 else "#DCE5DF"}"/>'
    for i in range(28))
s = s.replace('<g id="floors"></g>', f'<g>{floors}</g>')
s = s.replace('<span class="label">film i</span>', '<span class="label">Film 1</span>').replace('<span class="label">film ii</span>', '<span class="label">Film 2</span>').replace('<span class="label">film iii</span>', '<span class="label">Film 3</span>')
s = s.replace('Whenever things get technical there is a little gear marked <span style="font-variant:small-caps;letter-spacing:.1em;color:var(--sage)">under the hood</span>.',
              'Whenever things get technical there is a box marked <strong>Under the hood</strong>.')
s = s.replace('<div class="sig">Thank you for reading.</div>\n  <div>Set in EB Garamond and Cormorant Garamond. Figures rendered with matplotlib, films with ffmpeg, the model run with MLX.</div>',
              '<div>Thank you for reading. Set in Source Serif 4 and Inter. Figures rendered with matplotlib, films with ffmpeg, the model run with MLX.</div>')

SCRIPT = """<script>
/* highlight the current chapter in the contents list (no motion) */
const links=[...document.querySelectorAll('.toc a')], heads=links.map(a=>document.querySelector(a.getAttribute('href')));
function mark(){let k=0; heads.forEach((h,i)=>{ if(h && h.getBoundingClientRect().top<innerHeight*0.3) k=i; }); links.forEach((a,i)=>a.classList.toggle('on',i===k));}
addEventListener('scroll',mark,{passive:true}); mark();
</script>"""
s = re.sub(r"<script>.*?</script>", SCRIPT, s, count=1, flags=re.S)
p.write_text(s)
print("chapters", len(toc), "words", words, "minutes", minutes)
leftover = [w for w in ["reveal", "typing", "ornament", "hero", "canvas", "@keyframes", "animation", "climber", "draw", "pop"] if w in s]
print("leftover:", leftover)
