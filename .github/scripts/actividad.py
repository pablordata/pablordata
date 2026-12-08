"""Dibuja la gráfica de actividad de GitHub en naranja sobre azul (assets/actividad.svg)."""
import datetime as dt
import json
import urllib.request

USER = "pablordata"
URL = f"https://github-contributions-api.jogruber.de/v4/{USER}?y=last"
BG, EMPTY, TEXT, MUTED = "#0f1a2c", "#1c2b45", "#e8eef7", "#9aa8bd"
LEVELS = [EMPTY, "#5a2f1f", "#a8431c", "#e8531f", "#ff8a5c"]
MESES = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
CELL, GAP = 11, 3
STEP = CELL + GAP
LEFT, TOP = 46, 58

with urllib.request.urlopen(URL, timeout=30) as r:
    data = json.load(r)

days = sorted(data["contributions"], key=lambda d: d["date"])
total = data.get("total", {}).get("lastYear", sum(d["count"] for d in days))

# Agrupa por semanas que empiezan el domingo, como GitHub.
first = dt.date.fromisoformat(days[0]["date"])
start = first - dt.timedelta(days=(first.weekday() + 1) % 7)
cells, months, last_month = [], [], None
for d in days:
    day = dt.date.fromisoformat(d["date"])
    week = (day - start).days // 7
    row = (day.weekday() + 1) % 7
    x, y = LEFT + week * STEP, TOP + row * STEP
    color = LEVELS[max(0, min(4, int(d.get("level", 0))))]
    label = f'{d["count"]} contribuciones el {day.isoformat()}'
    cells.append(f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="2.5" fill="{color}"><title>{label}</title></rect>')
    if row == 0 and day.month != last_month:
        months.append(f'<text x="{x}" y="{TOP - 10}">{MESES[day.month - 1]}</text>')
        last_month = day.month

weeks = (dt.date.fromisoformat(days[-1]["date"]) - start).days // 7 + 1
width = LEFT + weeks * STEP + 22
height = TOP + 7 * STEP + 44
legend_x = width - 22 - 5 * STEP - 74
legend = "".join(
    f'<rect x="{legend_x + 46 + i * STEP}" y="{height - 30}" width="{CELL}" height="{CELL}" rx="2.5" fill="{c}"/>'
    for i, c in enumerate(LEVELS)
)

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{total} contribuciones en el último año">
<style>text{{font:12px "Segoe UI",Helvetica,Arial,sans-serif;fill:{MUTED}}} .t{{font-weight:600;font-size:14px;fill:{TEXT}}}</style>
<rect width="{width}" height="{height}" rx="12" fill="{BG}"/>
<text class="t" x="{LEFT}" y="26">{total} contribuciones en el último año</text>
{''.join(months)}
<text x="12" y="{TOP + 1 * STEP + 9}">Lun</text><text x="12" y="{TOP + 3 * STEP + 9}">Mié</text><text x="12" y="{TOP + 5 * STEP + 9}">Vie</text>
{''.join(cells)}
<text x="{legend_x}" y="{height - 21}">Menos</text>{legend}<text x="{legend_x + 50 + 5 * STEP}" y="{height - 21}">Más</text>
</svg>'''

with open("assets/actividad.svg", "w", encoding="utf-8") as f:
    f.write(svg)
print(f"OK: {total} contribuciones, {weeks} semanas")
