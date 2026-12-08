"""Dibuja la gráfica de actividad de GitHub en naranja sobre azul (assets/actividad.svg)."""
import datetime as dt
import json
import os
import urllib.request

USER = "pablordata"
URL = f"https://github-contributions-api.jogruber.de/v4/{USER}?y=last"
URL_ALL = f"https://github-contributions-api.jogruber.de/v4/{USER}?y=all"
os.makedirs("assets", exist_ok=True)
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


# ---------- Tarjeta de estadísticas ----------
with urllib.request.urlopen(URL_ALL, timeout=30) as r:
    alld = json.load(r)
hist = sorted(alld["contributions"], key=lambda d: d["date"])
today = dt.date.today()
hist = [d for d in hist if dt.date.fromisoformat(d["date"]) <= today]
since = next((d["date"] for d in hist if d["count"] > 0), hist[0]["date"])
grand = sum(d["count"] for d in hist)

best = cur = 0
best_end = None
for d in hist:
    cur = cur + 1 if d["count"] > 0 else 0
    if cur > best:
        best, best_end = cur, d["date"]
current = 0
for d in reversed(hist):
    if d["count"] > 0:
        current += 1
    elif d["date"] == today.isoformat() and current == 0:
        continue  # hoy todavía puede sumar
    else:
        break

def fmt(iso):
    x = dt.date.fromisoformat(iso)
    return f"{x.day} {MESES[x.month - 1].lower()} {x.year}"

dias = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
por_dia = [0] * 7
for d in days:
    por_dia[dt.date.fromisoformat(d["date"]).weekday()] += d["count"]
top_dia = dias[por_dia.index(max(por_dia))] if any(por_dia) else "—"

best_start = (dt.date.fromisoformat(best_end) - dt.timedelta(days=best - 1)).isoformat() if best_end else None
stats = [
    (f"{grand}", "contribuciones en total", f"desde {fmt(since)}"),
    (f"{total}", "en el último año", "últimos 12 meses"),
    (f"{current}", "días de racha actual", "seguidos con actividad"),
    (f"{best}", "días de racha más larga", f"{fmt(best_start)} – {fmt(best_end)}" if best_end else ""),
    (top_dia.capitalize(), "día más activo", "en el último año"),
]
W, H = width, 150
col = (W - 40) / len(stats)
items = []
for i, (num, lab, sub) in enumerate(stats):
    cx = 20 + col * i + col / 2
    items.append(
        f'<text x="{cx}" y="62" text-anchor="middle" class="{"n" if num.isdigit() else "n2"}">{num}</text>'
        f'<text x="{cx}" y="88" text-anchor="middle" class="l">{lab}</text>'
        f'<text x="{cx}" y="108" text-anchor="middle" class="s">{sub}</text>'
    )
    if i:
        x = 20 + col * i
        items.append(f'<line x1="{x}" y1="36" x2="{x}" y2="116" stroke="{EMPTY}" stroke-width="2"/>')
card = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Estadísticas de contribuciones de {USER}">
<style>text{{font-family:"Segoe UI",Helvetica,Arial,sans-serif}} .n{{font-size:30px;font-weight:700;fill:#ff7a4a}} .n2{{font-size:22px;font-weight:700;fill:#ff7a4a}} .l{{font-size:13px;font-weight:600;fill:{TEXT}}} .s{{font-size:11.5px;fill:{MUTED}}}</style>
<rect width="{W}" height="{H}" rx="12" fill="{BG}"/>
<rect x="20" y="{H - 14}" width="{W - 40}" height="3" rx="1.5" fill="#e8531f" opacity=".85"/>
{"".join(items)}
</svg>'''
with open("assets/estadisticas.svg", "w", encoding="utf-8") as f:
    f.write(card)
print(f"OK estadísticas: {grand} total, racha actual {current}, racha máxima {best}")
