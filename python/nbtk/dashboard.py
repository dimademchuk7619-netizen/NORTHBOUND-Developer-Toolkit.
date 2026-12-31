"""Render a standalone, offline HTML report."""
import base64
import hashlib
import html
import json
from pathlib import Path

CSS = """
:root{color-scheme:light;--bg:#edf2f7;--panel:#fff;--ink:#12202e;--muted:#536778;--line:#cad5df;
--accent:#1f6feb;--error:#b42318;--warning:#9a6700;--info:#0969da}
:root[data-theme=dark]{color-scheme:dark;--bg:#0d1620;--panel:#162330;--ink:#e7edf3;--muted:#9fb1bf;
--line:#324655;--accent:#58a6ff;--error:#ff7b72;--warning:#e3b341;--info:#79c0ff}
*{box-sizing:border-box}body{background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,sans-serif;
max-width:72rem;margin:auto;padding:1.25rem}header{display:flex;justify-content:space-between;gap:1rem;
align-items:center;border-bottom:3px solid var(--accent);margin-bottom:1rem}h1{font-size:1.35rem;margin:.5rem 0}
h2{font-size:2.2rem;margin:.25rem 0}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(9rem,1fr));gap:.75rem}
.card,.controls,section{background:var(--panel);border:1px solid var(--line);border-radius:.65rem;padding:.85rem}
.card dt{color:var(--muted);font-size:.85rem}.card dd{margin:.15rem 0;font-size:1.35rem;font-weight:700}
.controls{display:flex;flex-wrap:wrap;gap:.65rem;align-items:center;margin:1rem 0}
input,select,button{font:inherit;padding:.55rem;background:var(--panel);color:inherit;border:1px solid var(--line);
border-radius:.35rem}button{cursor:pointer}.chart{display:flex;align-items:end;gap:.5rem;height:8rem;margin-top:.75rem}
.bar{flex:1;min-width:1.5rem;background:var(--accent);border-radius:.25rem .25rem 0 0;position:relative}
.bar span{position:absolute;bottom:-1.35rem;width:100%;text-align:center;font-size:.7rem;color:var(--muted)}
section{margin:.75rem 0}ul{list-style:none;padding:0}li{background:var(--panel);border:1px solid var(--line);
border-left:6px solid var(--line);padding:.65rem .8rem;margin:.35rem 0;overflow-wrap:anywhere}
li[data-severity=error]{border-left-color:var(--error)}li[data-severity=warning]{border-left-color:var(--warning)}
li[data-severity=info]{border-left-color:var(--info)}.category{font-size:.75rem;color:var(--muted)}
@media(max-width:36rem){body{padding:.65rem}.controls{align-items:stretch}input,select{width:100%}
h2{font-size:1.7rem}.grid{grid-template-columns:repeat(2,1fr)}}
"""

JS = """
const q=document.getElementById('search'),s=document.getElementById('severity'),c=document.getElementById('category');
const theme=document.getElementById('theme');
function apply(){const t=q.value.toLowerCase();let n=0;
document.querySelectorAll('#results li').forEach(el=>{const ok=el.textContent.toLowerCase().includes(t)
&&(s.value===''||el.dataset.severity===s.value)&&(c.value===''||el.dataset.category===c.value);
el.hidden=!ok;if(ok)n++;});document.getElementById('shown').textContent=n+' shown';}
function setTheme(v){document.documentElement.dataset.theme=v;theme.textContent=v==='dark'?'Light theme':'Dark theme';}
theme.addEventListener('click',()=>setTheme(document.documentElement.dataset.theme==='dark'?'light':'dark'));
q.addEventListener('input',apply);s.addEventListener('change',apply);c.addEventListener('change',apply);
setTheme(matchMedia('(prefers-color-scheme:dark)').matches?'dark':'light');apply();
const counts={error:0,warning:0,info:0};document.querySelectorAll('#results li').forEach(el=>counts[el.dataset.severity]++);
const chart=document.getElementById('chart'),max=Math.max(1,...Object.values(counts));
Object.entries(counts).forEach(([k,v])=>{const b=document.createElement('div');b.className='bar';
b.style.height=(v/max*100)+'%';b.title=k+': '+v;const x=document.createElement('span');x.textContent=k;b.append(x);chart.append(b);});
"""

SECTIONS = (("findings", "Findings"), ("changes", "Changes"), ("added", "Added"), ("removed", "Removed"),
            ("duplicates", "Duplicate groups"), ("textures", "Textures"), ("problems", "Backup problems"),
            ("recommendations", "Recommendations"), ("errors", "Scan errors"), ("assets", "Assets"),
            ("dependencies", "Resource dependencies"), ("potentially_unused", "Potentially unused"))


def _text(item):
    if isinstance(item, dict) and {"severity", "code", "subject"} <= item.keys():
        return f"{item['severity']} {item['code']}: {item['subject']}. {item.get('message', '')}"
    return json.dumps(item, ensure_ascii=False)


def render(report):
    if not isinstance(report, dict):
        raise ValueError("Report must be a JSON object")
    parts = []
    for key, title in SECTIONS:
        items = report.get(key)
        if not isinstance(items, list) or not items:
            continue
        rows = []
        for item in items:
            severity = item.get("severity", "") if isinstance(item, dict) else ""
            code = item.get("code", "") if isinstance(item, dict) else ""
            text_code = str(code).upper()
            if text_code.startswith(("TEXTURE_", "TEXTURE")):
                category = "texture"
            elif text_code.startswith(("MATERIAL_", "MATERIAL")):
                category = "material"
            elif text_code.startswith(("NON_MANIFOLD", "OPEN_EDGES", "LOOSE_VERTICES",
                                      "DEGENERATE_FACES", "NGONS", "NO_UV", "UNAPPLIED_SCALE",
                                      "MISSING_MESH")):
                category = "geometry"
            elif text_code.startswith(("SHADOW_", "MOVABLE_", "LIGHT")):
                category = "lighting"
            elif text_code.startswith(("ENGINE_", "ENGINE")):
                category = "engine"
            elif text_code.startswith(("MODULE_", "MODULE")):
                category = "module"
            elif text_code.startswith(("DUPLICATE_", "DUPLICATE")):
                category = "duplicate"
            else:
                category = "other"
            rows.append(f'<li data-severity="{html.escape(str(severity))}" data-category="{html.escape(category)}">'
                        f'<span class="category">{html.escape(category)}</span> {html.escape(_text(item))}</li>')
        parts.append(f"<section><h3>{title}</h3><ul>{''.join(rows)}</ul></section>")
    stats = "".join(
        f"<div><dt>{html.escape(k.replace('_', ' '))}</dt><dd>{html.escape(str(v))}</dd></div>"
        for k, v in report.items() if k != "score" and isinstance(v, (int, float, str)))
    stats += "".join(
        f"<div><dt>{html.escape(k.replace('_', ' '))}</dt><dd>{html.escape(json.dumps(v, ensure_ascii=True))}</dd></div>"
        for k, v in report.items() if k in ("categories", "bytes_by_category",
                                             "optimization_profile") and isinstance(v, dict))
    score = html.escape(str(report.get("score", "N/A")))
    digest = base64.b64encode(hashlib.sha256(JS.encode()).digest()).decode()
    body = "".join(parts) or "<p>This report has no entries.</p>"
    return (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; '
        f"style-src 'unsafe-inline'; script-src 'sha256-{digest}'\">"
        f"<title>NORTHBOUND Report</title><style>{CSS}</style></head><body>"
        f"<header><h1>NORTHBOUND project report</h1><button id=\"theme\" type=\"button\">Dark theme</button></header>"
        f"<h2>Health score: {score}</h2><dl class=\"grid\">{stats}</dl>"
        '<div id="chart" class="chart" role="img" aria-label="Severity chart"></div>'
        '<div class="controls"><label for="search">Filter</label><input id="search" type="search">'
        '<label for="severity">Severity</label><select id="severity"><option value="">All</option>'
        "<option>error</option><option>warning</option><option>info</option></select>"
        '<label for="category">Category</label><select id="category"><option value="">All</option>'
        '<option>texture</option><option>material</option><option>geometry</option><option>lighting</option>'
        '<option>engine</option><option>module</option><option>duplicate</option><option>other</option></select>'
        '<span id="shown" role="status"></span></div>'
        f'<main id="results">{body}</main><script>{JS}</script></body></html>'
    )


def write(report, output):
    """Write the page to a new file; never overwrite."""
    page = render(report)
    output = Path(output)
    with output.open("x", encoding="utf-8") as stream:
        stream.write(page)
    return output
