"""Render a standalone, offline HTML report."""
import base64
import hashlib
import html
import json
from pathlib import Path

CSS = """
:root{color-scheme:light dark;--bg:#eef1f4;--panel:#fff;--ink:#16222d;--muted:#566674;--line:#c5ced6;
--error:#b3261e;--warning:#8a5a00;--info:#17608f}
@media(prefers-color-scheme:dark){:root{--bg:#101820;--panel:#1a2631;--ink:#e5eaf0;--muted:#9fb0bf;
--line:#344553;--error:#ff8a80;--warning:#f2c14e;--info:#79c0f2}}
body{background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,sans-serif;max-width:64rem;margin:0 auto;padding:1.5rem}
header{border-bottom:3px solid var(--ink);margin-bottom:1rem}
h1{font-size:1.3rem;margin:0}h2{font-size:2.4rem;margin:.3rem 0}
dl{display:flex;flex-wrap:wrap;gap:1.5rem}dt{color:var(--muted)}dd{margin:0;font-size:1.3rem}
.controls{display:flex;flex-wrap:wrap;gap:.75rem;align-items:center}
input,select{font:inherit;padding:.5rem;background:var(--panel);color:inherit;border:1px solid var(--line)}
ul{list-style:none;padding:0}li{background:var(--panel);border:1px solid var(--line);border-left:6px solid var(--line);
padding:.6rem .8rem;margin:.4rem 0;overflow-wrap:anywhere}
li[data-severity=error]{border-left-color:var(--error)}li[data-severity=warning]{border-left-color:var(--warning)}
li[data-severity=info]{border-left-color:var(--info)}
"""

JS = """
const q=document.getElementById('search'),s=document.getElementById('severity');
function apply(){const t=q.value.toLowerCase();let n=0;
document.querySelectorAll('#results li').forEach(el=>{
el.hidden=!el.textContent.toLowerCase().includes(t)||(s.value!==''&&el.dataset.severity!==s.value);
if(!el.hidden)n++;});document.getElementById('shown').textContent=n+' shown';}
q.addEventListener('input',apply);s.addEventListener('change',apply);apply();
"""

SECTIONS = (("findings", "Findings"), ("changes", "Changes"), ("added", "Added"), ("removed", "Removed"),
            ("duplicates", "Duplicate groups"), ("textures", "Textures"), ("problems", "Backup problems"),
            ("recommendations", "Recommendations"), ("errors", "Scan errors"))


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
            rows.append(f'<li data-severity="{html.escape(str(severity))}">{html.escape(_text(item))}</li>')
        parts.append(f"<section><h3>{title}</h3><ul>{''.join(rows)}</ul></section>")
    stats = "".join(
        f"<div><dt>{html.escape(k.replace('_', ' '))}</dt><dd>{html.escape(str(v))}</dd></div>"
        for k, v in report.items() if k != "score" and isinstance(v, (int, float, str)))
    score = html.escape(str(report.get("score", "N/A")))
    digest = base64.b64encode(hashlib.sha256(JS.encode()).digest()).decode()
    body = "".join(parts) or "<p>This report has no entries.</p>"
    return (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; '
        f"style-src 'unsafe-inline'; script-src 'sha256-{digest}'\">"
        f"<title>NORTHBOUND Report</title><style>{CSS}</style></head><body>"
        f"<header><h1>NORTHBOUND project report</h1></header><h2>Health score: {score}</h2><dl>{stats}</dl>"
        '<div class="controls"><label for="search">Filter</label><input id="search" type="search">'
        '<label for="severity">Severity</label><select id="severity"><option value="">All</option>'
        "<option>error</option><option>warning</option><option>info</option></select>"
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
