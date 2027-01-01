import time
from collections import Counter
from top_picks.integration import load_top_picks

start = time.time()

print("=== TOP PICKS FINAL VERIFICATION ===", flush=True)

picks, warnings = load_top_picks()

print("\n=== PROJECTION COVERAGE ===")
print("Total qualifying picks:", len(picks))
print("NFL picks:", sum(p["sport"] == "NFL" for p in picks))
print("NBA picks:", sum(p["sport"] == "NBA" for p in picks))
print("10/10 picks:", sum(p["hits"] == 10 for p in picks))
print("9/10 picks:", sum(p["hits"] == 9 for p in picks))

errors = []
keys = []

for p in picks:
    key = (
        p["sport"],
        p["game_id"],
        p["player_id"],
        p["target"],
    )
    keys.append(key)

    values = p["game_values"]
    threshold = p["threshold"]

    if len(values) != 10:
        errors.append((key, "Incorrect history length"))

    hits = sum(v >= threshold for v in values)

    if hits != p["hits"] or hits not in (9, 10):
        errors.append((key, "Incorrect qualification"))

    if threshold > p["projection"] or threshold <= 0:
        errors.append((key, "Invalid threshold"))

    if p["sport"] == "NBA":
        if p["target"] in ("ast", "reb"):
            if threshold % 2 != 0:
                errors.append((key, "Incorrect rounding"))

        if p["target"] in ("pts", "pra"):
            if threshold % 5 != 0:
                errors.append((key, "Incorrect rounding"))

duplicates = len(keys) - len(set(keys))

print("\n=== VALIDATION ===")
print("Duplicate picks:", duplicates)
print("Calculation errors:", len(errors))
print("Target coverage:", dict(Counter(
    (p["sport"] + " " + p["target"]) for p in picks
)))
print("Execution time:", round(time.time() - start, 2), "seconds")

print("\n=== SAMPLE QUALIFYING PICKS ===")
for p in picks[:20]:
    print(
        p["sport"],
        p["player_name"],
        p["target"],
        "Projection:", round(p["projection"], 2),
        "Threshold:", p["threshold"],
        "Hits:", str(p["hits"]) + "/10",
    )

print("\n=== DATA AVAILABILITY WARNINGS ===")
for warning in warnings[:30]:
    print(warning)

for error in errors[:20]:
    print("ERROR:", error)

print("\n=== FINAL RESULT ===")

if errors or duplicates:
    print("FAILED")
elif not picks:
    print("INCONCLUSIVE: No qualifying picks returned")
elif warnings:
    print("PARTIAL PASS: Review source warnings")
else:
    print("CALCULATION CHECKS PASSED")

print("Model training: NOT PERFORMED")
print("Database modifications: NONE")
