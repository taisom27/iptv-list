"""
Análisis estadístico histórico de El Gordo de la Primitiva (2005-2026)
-----------------------------------------------------------------------
5 números del 1-54 + CLAVE del 0-9
Sorteo: domingos
IMPORTANTE: La lotería es aleatoria. Análisis educativo/estadístico.
"""

import openpyxl
from collections import Counter, defaultdict
from datetime import date
import math

XLSX_FILE = "gordo_historico.xlsx"
TODAY = date(2026, 5, 17)
NEXT_DRAW = "domingo 17/05/2026 (HOY)"

# ─── 1. Cargar datos ───────────────────────────────────────────────────────────

wb = openpyxl.load_workbook(XLSX_FILE)
ws = wb.active

draws = []
for row in ws.iter_rows(values_only=True):
    if row[0] is None or row[0] == "FECHA":
        continue
    try:
        fecha = row[0].date() if hasattr(row[0], "date") else row[0]
        nums = tuple(int(row[i]) for i in range(1, 6))
        clave = int(row[6])
        draws.append((fecha, nums, clave))
    except (TypeError, ValueError):
        continue

draws.sort(key=lambda x: x[0])
total = len(draws)
print(f"✓ Sorteos cargados: {total}  ({draws[0][0]} → {draws[-1][0]})")
print(f"  Próximo sorteo: {NEXT_DRAW}\n")

# ─── 2. Frecuencia global ──────────────────────────────────────────────────────

counter = Counter()
clave_counter = Counter()
for _, nums, clave in draws:
    counter.update(nums)
    clave_counter[clave] += 1

print("=" * 65)
print("FRECUENCIA GLOBAL — números 1-54 (todos los sorteos)")
print("=" * 65)
print(f"{'Nº':>4} | {'Veces':>6} | {'%':>6} | {'Gráfico'}")
print("-" * 65)
max_freq = max(counter.values())
for num in range(1, 55):
    freq = counter[num]
    pct = freq / total * 100
    bar = "█" * round(freq / max_freq * 28)
    print(f"  {num:02d} | {freq:6d} | {pct:5.1f}% | {bar}")

print("\nFRECUENCIA CLAVE (0-9):")
print(f"{'Clave':>6} | {'Veces':>6} | {'%':>6} | {'Gráfico'}")
print("-" * 40)
max_clave = max(clave_counter.values())
for c in range(10):
    freq = clave_counter[c]
    pct = freq / total * 100
    bar = "█" * round(freq / max_clave * 20)
    print(f"     {c:1d} | {freq:6d} | {pct:5.1f}% | {bar}")

# ─── 3. Ventanas recientes ────────────────────────────────────────────────────

WINDOWS = [30, 90, 180, 365]
recent_scores = defaultdict(float)
recent_clave_scores = defaultdict(float)

print("\n" + "=" * 65)
print("FRECUENCIA EN VENTANAS RECIENTES")
print("=" * 65)

for w in WINDOWS:
    recent = [(d, nums, c) for d, nums, c in draws if (TODAY - d).days <= w]
    cnt = Counter()
    cnt_c = Counter()
    for _, nums, c in recent:
        cnt.update(nums)
        cnt_c[c] += 1
    n = len(recent)
    if n == 0:
        continue

    print(f"\n  Últimos {w} días  ({n} sorteos)")
    top = cnt.most_common(8)
    cold_val = min(cnt[num] for num in range(1, 55))
    cold = [(num, cnt[num]) for num in range(1, 55) if cnt[num] == cold_val]
    top_c = cnt_c.most_common(3)

    print(f"  TOP 8 números:  {[f'{x[0]:02d}({x[1]})' for x in top]}")
    print(f"  Menos vistos:   {[f'{x[0]:02d}({x[1]})' for x in cold[:8]]}")
    print(f"  TOP 3 claves:   {[f'{x[0]}({x[1]})' for x in top_c]}")

    weight = 1 / w
    for num in range(1, 55):
        recent_scores[num] += (cnt[num] / n) * weight
    for c in range(10):
        recent_clave_scores[c] += (cnt_c[c] / n) * weight

# ─── 4. Números fríos ─────────────────────────────────────────────────────────

print("\n" + "=" * 65)
print("NÚMEROS FRÍOS (días sin aparecer)")
print("=" * 65)

last_seen = {}
for fecha, nums, _ in draws:
    for n in nums:
        last_seen[n] = fecha

overdue = {num: (TODAY - last_seen[num]).days if num in last_seen else 9999
           for num in range(1, 55)}

print(f"{'Nº':>4} | {'Última vez':>12} | {'Días sin salir':>14}")
print("-" * 38)
for num, days in sorted(overdue.items(), key=lambda x: -x[1])[:15]:
    ls = last_seen.get(num, "nunca")
    print(f"  {num:02d} | {str(ls):>12} | {days:>14}")

# CLAVE fría
last_seen_clave = {}
for fecha, _, c in draws:
    last_seen_clave[c] = fecha
overdue_clave = {c: (TODAY - last_seen_clave[c]).days if c in last_seen_clave else 9999
                 for c in range(10)}

print("\nCLAVES frías:")
for c, days in sorted(overdue_clave.items(), key=lambda x: -x[1])[:5]:
    print(f"  Clave {c}: {days} días sin salir (última: {last_seen_clave.get(c,'nunca')})")

# ─── 5. Paridad y suma ────────────────────────────────────────────────────────

print("\n" + "=" * 65)
print("PATRONES: PARES/IMPARES Y SUMA")
print("=" * 65)

even_count = Counter()
sums = []
for _, nums, _ in draws:
    evens = sum(1 for n in nums if n % 2 == 0)
    even_count[evens] += 1
    sums.append(sum(nums))

print("\nDistribución pares en combinación ganadora (5 bolas):")
for evens, cnt in sorted(even_count.items()):
    pct = cnt / total * 100
    bar = "█" * round(cnt / total * 40)
    print(f"  {evens} pares: {cnt:5d} ({pct:4.1f}%) {bar}")

most_common_evens = even_count.most_common(1)[0][0]
mean_sum = sum(sums) / len(sums)
variance = sum((s - mean_sum) ** 2 for s in sums) / len(sums)
std_sum = math.sqrt(variance)
print(f"\n→ Patrón más frecuente: {most_common_evens} pares")
print(f"  Suma media: {mean_sum:.1f}  |  Desviación: {std_sum:.1f}")
print(f"  Rango típico de suma: {mean_sum - std_sum:.0f} – {mean_sum + std_sum:.0f}")

# ─── 6. Puntuación combinada ──────────────────────────────────────────────────

print("\n" + "=" * 65)
print("PUNTUACIÓN COMBINADA (hist 30% + reciente 50% + overdue 20%)")
print("=" * 65)

global_norm = {num: counter[num] / total for num in range(1, 55)}
max_overdue = max(overdue.values())
max_recent = max(recent_scores.values())

combined = {}
for num in range(1, 55):
    combined[num] = (
        global_norm[num] * 0.30 +
        (recent_scores[num] / max_recent) * 0.50 +
        (overdue[num] / max_overdue) * 0.20
    )

ranked = sorted(combined.items(), key=lambda x: -x[1])

print(f"\n{'Nº':>4} | {'Score':>8} | {'Hist%':>7} | {'Reciente':>9} | {'Días sin':>9}")
print("-" * 55)
for num, score in ranked[:20]:
    print(
        f"  {num:02d} | {score:8.5f} | {global_norm[num]*100:6.1f}% "
        f"| {recent_scores[num]/max_recent*100:8.1f}% "
        f"| {overdue[num]:8d}d"
    )

# CLAVE score
max_overdue_c = max(overdue_clave.values())
max_recent_c = max(recent_clave_scores.values())
global_norm_c = {c: clave_counter[c] / total for c in range(10)}

clave_combined = {}
for c in range(10):
    clave_combined[c] = (
        global_norm_c[c] * 0.30 +
        (recent_clave_scores[c] / max_recent_c) * 0.50 +
        (overdue_clave[c] / max_overdue_c) * 0.20
    )

ranked_clave = sorted(clave_combined.items(), key=lambda x: -x[1])

# ─── 7. Combinaciones sugeridas ───────────────────────────────────────────────

candidates = [num for num, _ in ranked]
mean_s = mean_sum
std_s = std_sum

def build_combo(pool, target_evens, sum_min, sum_max):
    selected = []
    for num in pool:
        if len(selected) == 5:
            break
        trial = selected + [num]
        evens = sum(1 for n in trial if n % 2 == 0)
        if len(trial) == 5:
            if evens == target_evens and sum_min <= sum(trial) <= sum_max:
                selected.append(num)
        else:
            selected.append(num)
    return sorted(selected) if len(selected) == 5 else None

combo1 = None
for te in [most_common_evens, most_common_evens - 1, most_common_evens + 1, 2, 3]:
    combo1 = build_combo(candidates, te, mean_s - std_s, mean_s + std_s)
    if combo1:
        break
if not combo1:
    combo1 = sorted(candidates[:5])

clave1 = ranked_clave[0][0]

# Segunda combinación
candidates2 = [n for n in candidates if n not in combo1]
combo2 = None
for te in [most_common_evens, most_common_evens - 1, most_common_evens + 1]:
    combo2 = build_combo(candidates2, te, mean_s - std_s, mean_s + std_s)
    if combo2:
        break
if not combo2:
    combo2 = sorted(candidates2[:5])

clave2 = ranked_clave[1][0]

print("\n" + "=" * 65)
print(f"COMBINACIONES SUGERIDAS — {NEXT_DRAW}")
print("=" * 65)

print(f"\n  ★ APUESTA 1: {' - '.join(f'{n:02d}' for n in combo1)}   CLAVE: {clave1}")
print(f"     Suma: {sum(combo1)} | Pares: {sum(1 for n in combo1 if n%2==0)} | Impares: {sum(1 for n in combo1 if n%2!=0)}")
print(f"\n  ★ APUESTA 2: {' - '.join(f'{n:02d}' for n in combo2)}   CLAVE: {clave2}")
print(f"     Suma: {sum(combo2)} | Pares: {sum(1 for n in combo2 if n%2==0)} | Impares: {sum(1 for n in combo2 if n%2!=0)}")

# ─── 8. Explicación detallada ─────────────────────────────────────────────────

print("\n" + "=" * 65)
print("¿POR QUÉ ESTOS NÚMEROS? — EXPLICACIÓN APUESTA 1")
print("=" * 65)
for n in combo1:
    days = overdue[n]
    rec_pct = recent_scores[n] / max_recent * 100
    hist_pct = global_norm[n] * 100
    print(f"\n  [{n:02d}]  score={combined[n]:.5f}")
    print(f"    • Frecuencia histórica: {hist_pct:.1f}% de sorteos")
    print(f"    • Puntuación reciente:  {rec_pct:.1f}% (relativa al máximo)")
    print(f"    • Días sin aparecer:    {days}d")

print(f"\n  [CLAVE {clave1}]  score={clave_combined[clave1]:.5f}")
print(f"    • Aparece en {clave_counter[clave1]} sorteos ({clave_counter[clave1]/total*100:.1f}%)")
print(f"    • Días sin salir: {overdue_clave[clave1]}d")

print("\n" + "=" * 65)
print("ADVERTENCIA ESTADÍSTICA")
print("=" * 65)
print(f"""
  El Gordo de la Primitiva: C(54,5) × 10 = {math.comb(54,5) * 10:,} combinaciones posibles
  Probabilidad de acertar 5+CLAVE: 1 / {math.comb(54,5)*10:,} ≈ {1/(math.comb(54,5)*10)*100:.8f}%

  Cada sorteo es INDEPENDIENTE. Las bolas no tienen memoria.
  Este análisis es ENTRETENIMIENTO e ILUSTRACIÓN EDUCATIVA.
  Juega con responsabilidad.
""")
