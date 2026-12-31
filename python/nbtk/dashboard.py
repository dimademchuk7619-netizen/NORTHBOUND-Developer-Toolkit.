"""Render a standalone, offline HTML report."""
import html
import json

def render(report):
    rows = []
    for item in report.get("findings", report.get("changes", [])):
        rows.append("<li>" + html.escape(json.dumps(item, ensure_ascii=False)) + "</li>")
    score = html.escape(str(report.get("score", "N/A")))
    return """<!doctype html><html lang="en"><meta charset="utf-8">
<title>NORTHBOUND Report</title><style>
body{background:#101820;color:#e5eaf0;font:16px system-ui;max-width:900px;margin:40px auto;padding:20px}
input,li{padding:12px;background:#202d38;color:inherit;border:1px solid #43505d;border-radius:8px;margin:8px 0;overflow-wrap:anywhere}input{width:90%}
</style><h1>NORTHBOUND | Project report</h1><h2>Health score: """ + score + """</h2>
<label for="search">Filter findings</label><input id="search" type="search">
<ul id="results">""" + "".join(rows) + """</ul><script>
document.getElementById('search').addEventListener('input',function(){
const q=this.value.toLowerCase();
document.querySelectorAll('#results li').forEach(el=>{el.hidden=!el.textContent.toLowerCase().includes(q)});
});
</script></html>"""
