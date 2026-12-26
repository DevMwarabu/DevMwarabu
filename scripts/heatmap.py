"""Draws assets/heatmap.svg: the contributions of the last year, in the colours of the banner.

It reads the calendar that GitHub shows to everybody, so it needs no key and shows nothing private.
"""
import datetime
import re
import urllib.request

USER = "DevMwarabu"
BACK, TEXT, SOFT = "#1a1405", "#ffc42e", "#b9a878"
SHADES = ("#33290f", "#8a681a", "#bd8c1f", "#ffc42e", "#fff0bf")
CELL, STEP, LEFT, TOP = 17, 21.4, 72, 108

request = urllib.request.Request(f"https://github.com/users/{USER}/contributions", headers={"User-Agent": "profile-heatmap"})
page = urllib.request.urlopen(request, timeout=30).read().decode()
days = []
for tag in re.findall(r"<td[^>]*data-date=[^>]*>", page):
    date, level = re.search(r'data-date="([\d-]+)"', tag), re.search(r'data-level="(\d)"', tag)
    days.append((datetime.date.fromisoformat(date[1]), int(level[1])))
days.sort()
total = re.search(r"([\d,]+)\s+contributions?\s+in the last year", page)
if len(days) < 300 or not total:
    raise SystemExit("GitHub's calendar looks different now, so the old picture stays.")

first = days[0][0] - datetime.timedelta(days=(days[0][0].weekday() + 1) % 7)  # weeks begin on Sunday
cells, months, seen = [], [], None
for date, level in days:
    week, day = divmod((date - first).days, 7)
    x, y = LEFT + week * STEP, TOP + day * STEP
    cells.append(f'<rect class="d" style="animation-delay:{week * .02 + day * .03:.2f}s" x="{x:.1f}" y="{y:.1f}" width="{CELL}" height="{CELL}" rx="5" fill="{SHADES[level]}"/>')
    if date.day <= 7 and day == 0 and date.month != seen:
        seen = date.month
        months.append(f'<text x="{x:.1f}" y="{TOP - 14}">{date:%b}</text>')
names = "".join(f'<text x="28" y="{TOP + n * STEP + 13.5:.1f}">{name}</text>' for n, name in ((1, "Mon"), (3, "Wed"), (5, "Fri")))
key = "".join(f'<rect x="{1056 + n * 24}" y="38" width="{CELL}" height="{CELL}" rx="5" fill="{shade}"/>' for n, shade in enumerate(SHADES))

with open("assets/heatmap.svg", "w", encoding="utf-8") as file:
    file.write(f'''<svg xmlns="http://www.w3.org/2000/svg" width="1240" height="280" viewBox="0 0 1240 280" role="img" aria-label="{total[1]} contributions in the last year">
<style>
.d{{animation:rise .6s ease-out both}}
@keyframes rise{{from{{opacity:.35}}to{{opacity:1}}}}
@media (prefers-reduced-motion:reduce){{.d{{animation:none}}}}
</style>
<rect width="1240" height="280" rx="30" fill="{BACK}"/>
<g font-family="-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif">
<text x="28" y="56" font-size="28" font-weight="800" fill="{TEXT}">{total[1]} contributions in the last year</text>
<g font-size="15" fill="{SOFT}"><text x="1014" y="52">Less</text>{key}<text x="1180" y="52">More</text>{"".join(months)}{names}</g>
</g>
{"".join(cells)}
</svg>
''')
print(total[1], "contributions,", len(days), "days")
