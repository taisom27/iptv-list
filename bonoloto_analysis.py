"""
Análisis estadístico histórico de la Bonoloto (2013-2026)
----------------------------------------------------------
IMPORTANTE: La lotería es aleatoria. Este análisis es educativo/estadístico.
El pasado NO predice el futuro en sorteos aleatorios.
"""

import csv
from collections import Counter, defaultdict
from datetime import datetime, date
import math

CSV_FILE = "bonoloto_historico.csv"
TODAY = date(2026, 5, 17)
NEXT_DRAW = "lunes 18/05/2026"

# ─── 1. Cargar datos ───────────────────────────────────────────────────────────

draws = []
with open(CSV_FILE, newline="", encoding="utf-8-sig") as f:
    reader = csv.reader(f)
    next(reader)  # skip header
    for row in reader:
        if len(row) < 9:
            continue
        try:
            fecha = datetime.strptime(row[0].strip(), "%d/%m/%Y").date()
            nums = tuple(int(row[i].strip()) for i in range(1, 7))
            comp = int(row[7].strip())
            reint = int(row[8].strip())
            draws.append((fecha, nums, comp, reint))
        except (ValueError, IndexError):
            continue

draws.sort(key=lambda x: x[0])  # orden cronológico
total = len(draws)
print(f"✓ Sorteos cargados: {total}  ({draws[0][0]} → {draws[-1][0]})\n")

# ─── 2. Frecuencia global ──────────────────────────────────────────────────────

counter = Counter()
for _, nums, _, _ in draws:
    counter.update(nums)

print("=" * 60)
print("FRECUENCIA GLOBAL (todos los sorteos)")
print("=" * 60)
print(f"{'Nº':>4} | {'Veces':>6} | {'%':>6} | {'Gráfico'}")
print("-" * 60)
max_freq = max(counter.values())
for num in range(1, 50):
    freq = counter[num]
    pct = freq / total * 100
    bar = "█" * round(freq / max_freq * 30)
    print(f"  {num:02d} | {freq:6d} | {pct:5.1f}% | {bar}")

# ─── 3. Análisis por ventana reciente ─────────────────────────────────────────

WINDOWS = [30, 90, 180, 365]

recent_scores = defaultdict(float)  # puntuación combinada

print("\n" + "=" * 60)
print("FRECUENCIA EN VENTANAS RECIENTES")
print("=" * 60)

for w in WINDOWS:
    cutoff = date(TODAY.year, TODAY.month, TODAY.day)
    recent = [(d, nums, c, r) for d, nums, c, r in draws
              if (cutoff - d).days <= w]
    cnt = Counter()
    for _, nums, _, _ in recent:
        cnt.update(nums)
    n = len(recent)
    if n == 0:
        continue

    print(f"\n  Últimos {w} días  ({n} sorteos)")
    top = cnt.most_common(10)
    cold = sorted([(num, cnt[num]) for num in range(1, 50)
                   if cnt[num] == min(cnt.values())], key=lambda x: x[0])

    print(f"  TOP 10 más frecuentes: {[f'{x[0]:02d}({x[1]})' for x in top]}")
    print(f"  Menos aparecidos:      {[f'{x[0]:02d}({x[1]})' for x in cold[:10]]}")

    # Peso mayor a ventanas más recientes
    weight = 1 / w
    for num in range(1, 50):
        freq_norm = cnt[num] / n
        recent_scores[num] += freq_norm * weight

# ─── 4. Análisis de "números fríos" (overdue) ─────────────────────────────────

print("\n" + "=" * 60)
print("ANÁLISIS DE NÚMEROS FRÍOS (días sin aparecer)")
print("=" * 60)

last_seen = {}
for fecha, nums, _, _ in draws:
    for n in nums:
        last_seen[n] = fecha

overdue_scores = {}
for num in range(1, 50):
    if num in last_seen:
        days_ago = (TODAY - last_seen[num]).days
    else:
        days_ago = 9999
    overdue_scores[num] = days_ago

print(f"{'Nº':>4} | {'Última vez':>12} | {'Días sin salir':>14}")
print("-" * 40)
for num, days in sorted(overdue_scores.items(), key=lambda x: -x[1])[:15]:
    ls = last_seen.get(num, "nunca")
    print(f"  {num:02d} | {str(ls):>12} | {days:>14}")

# ─── 5. Análisis de paridad y rangos ──────────────────────────────────────────

print("\n" + "=" * 60)
print("ANÁLISIS DE PATRONES (pares/impares, rangos)")
print("=" * 60)

even_count = Counter()
range_count = Counter()

for _, nums, _, _ in draws:
    evens = sum(1 for n in nums if n % 2 == 0)
    even_count[evens] += 1
    ranges = tuple(sorted({
        "1-10": sum(1 for n in nums if 1 <= n <= 10),
        "11-20": sum(1 for n in nums if 11 <= n <= 20),
        "21-30": sum(1 for n in nums if 21 <= n <= 30),
        "31-40": sum(1 for n in nums if 31 <= n <= 40),
        "41-49": sum(1 for n in nums if 41 <= n <= 49),
    }.items()))

print("\nDistribución pares en combinación ganadora:")
for evens, cnt in sorted(even_count.items()):
    pct = cnt / total * 100
    bar = "█" * round(cnt / total * 50)
    print(f"  {evens} pares: {cnt:5d} ({pct:4.1f}%) {bar}")

most_common_evens = even_count.most_common(1)[0][0]
print(f"\n→ Lo más frecuente: combinaciones con {most_common_evens} números pares")

# ─── 6. Suma típica de combinación ────────────────────────────────────────────

print("\n" + "=" * 60)
print("SUMA ESTADÍSTICA DE LAS COMBINACIONES GANADORAS")
print("=" * 60)

sums = [sum(nums) for _, nums, _, _ in draws]
mean_sum = sum(sums) / len(sums)
variance = sum((s - mean_sum) ** 2 for s in sums) / len(sums)
std_sum = math.sqrt(variance)
print(f"  Suma media:  {mean_sum:.1f}")
print(f"  Desviación:  {std_sum:.1f}")
print(f"  Rango típico: {mean_sum - std_sum:.0f} – {mean_sum + std_sum:.0f}")

# ─── 7. Puntuación combinada y generación de combinación ─────────────────────

print("\n" + "=" * 60)
print("PUNTUACIÓN COMBINADA (recencia + frecuencia global + overdue)")
print("=" * 60)

global_freq_norm = {num: counter[num] / total for num in range(1, 50)}
max_overdue = max(overdue_scores.values())

combined_score = {}
for num in range(1, 50):
    # Componentes:
    # A) Frecuencia histórica global (peso 30%)
    score_hist = global_freq_norm[num] * 0.30

    # B) Frecuencia reciente ponderada (peso 50%)
    max_recent = max(recent_scores.values())
    score_rec = (recent_scores[num] / max_recent) * 0.50

    # C) "Overdue" — lleva mucho sin salir (peso 20%)
    score_overdue = (overdue_scores[num] / max_overdue) * 0.20

    combined_score[num] = score_hist + score_rec + score_overdue

ranked = sorted(combined_score.items(), key=lambda x: -x[1])

print(f"\n{'Nº':>4} | {'Score':>8} | {'Hist%':>7} | {'Reciente':>9} | {'Días sin':>9}")
print("-" * 55)
for num, score in ranked[:20]:
    print(
        f"  {num:02d} | {score:8.5f} | {global_freq_norm[num]*100:6.1f}% "
        f"| {recent_scores[num]/max(recent_scores.values())*100:8.1f}% "
        f"| {overdue_scores[num]:8d}d"
    )

# ─── 8. Construcción de la combinación sugerida ───────────────────────────────

print("\n" + "=" * 60)
print(f"COMBINACIÓN SUGERIDA PARA {NEXT_DRAW}")
print("=" * 60)

# Filtrar para cumplir con distribución típica:
# - 2 o 3 pares (lo más frecuente estadísticamente)
# - suma dentro del rango típico
# - al menos 1 número de cada decena si es posible

candidates = [num for num, _ in ranked]

def build_combination(candidates, target_evens=3, target_sum_range=(100, 175)):
    selected = []
    for num in candidates:
        if len(selected) == 6:
            break
        trial = selected + [num]
        evens = sum(1 for n in trial if n % 2 == 0)
        if len(trial) == 6:
            if evens != target_evens:
                continue
            s = sum(trial)
            if not (target_sum_range[0] <= s <= target_sum_range[1]):
                continue
        selected.append(num)
    return sorted(selected) if len(selected) == 6 else None

combo = None
for te in [3, 2, 4]:
    combo = build_combination(candidates, target_evens=te)
    if combo:
        break

if not combo:
    combo = sorted([num for num, _ in ranked[:6]])

comp_candidates = [num for num, _ in ranked if num not in combo]
comp_sugerido = comp_candidates[0] if comp_candidates else 1

print(f"\n  Combinación principal: {' - '.join(f'{n:02d}' for n in combo)}")
print(f"  Complementario sugerido: {comp_sugerido:02d}")
print(f"  Suma total: {sum(combo)}")
print(f"  Pares en combinación: {sum(1 for n in combo if n % 2 == 0)}")
print(f"  Impares en combinación: {sum(1 for n in combo if n % 2 != 0)}")

# ─── 9. Explicación del porqué ────────────────────────────────────────────────

print("\n" + "=" * 60)
print("¿POR QUÉ ESTOS NÚMEROS? — EXPLICACIÓN")
print("=" * 60)
for n in combo:
    hist_pct = global_freq_norm[n] * 100
    days = overdue_scores[n]
    rec_pct = recent_scores[n] / max(recent_scores.values()) * 100
    print(f"\n  [{n:02d}]")
    print(f"    • Aparece el {hist_pct:.1f}% de los sorteos históricos")
    print(f"    • Puntuación reciente: {rec_pct:.1f}% (relativa al más frecuente)")
    print(f"    • Lleva {days} días sin aparecer")
    score_a = global_freq_norm[n] * 0.30
    score_b = recent_scores[n] / max(recent_scores.values()) * 0.50
    score_c = overdue_scores[n] / max_overdue * 0.20
    print(f"    • Score final: {combined_score[n]:.5f}  (hist={score_a:.4f} | rec={score_b:.4f} | overdue={score_c:.4f})")

print("\n" + "=" * 60)
print("ADVERTENCIA ESTADÍSTICA FUNDAMENTAL")
print("=" * 60)
print("""
  La Bonoloto usa bolas físicas en un bombo. Cada extracción
  es un evento INDEPENDIENTE — las bolas no tienen memoria.

  La probabilidad de acertar 6 de 6 es:
    1 / C(49,6) = 1 / 13.983.816 ≈ 0.0000072%

  Ningún análisis estadístico cambia esa probabilidad.
  Este análisis es ENTRETENIMIENTO e ILUSTRACIÓN EDUCATIVA
  de conceptos estadísticos, no una herramienta de predicción.

  Si juegas: hazlo con responsabilidad y dentro de tus medios.
""")
