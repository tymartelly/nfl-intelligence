from top_picks.engine import (
    rounded_threshold,
    evaluate_pick,
)

rounding_cases = [
    ("NBA", "PTS", 13.88, 10),
    ("NBA", "PTS", 27.63, 25),
    ("NBA", "AST", 9.30, 8),
    ("NBA", "AST", 7.60, 6),
    ("NBA", "REB", 11.84, 10),
    ("NBA", "REB", 13.88, 12),
    ("NBA", "PRA", 33.87, 30),
    ("NBA", "3PM", 2.91, 2),
    ("NBA", "STL", 1.92, 1),
    ("NBA", "BLK", 2.19, 2),
    ("NFL", "passing_yards", 263.81, 250),
    ("NFL", "passing_attempts", 33.90, 30),
    ("NFL", "rushing_yards", 76.83, 70),
    ("NFL", "rushing_attempts", 14.90, 14),
    ("NFL", "receiving_yards", 83.72, 80),
    ("NFL", "receptions", 6.87, 6),
    ("NBA", "AST", 8.00, 8),
    ("NBA", "AST", 7.999, 6),
    ("NBA", "AST", 1.99, None),
    ("NBA", "PTS", 0, None),
    ("NBA", "PTS", None, None),
    ("NBA", "PTS", float("nan"), None),
]

print("\n=== STEP 2: ROUNDING ENGINE ===")

for sport, target, projection, expected in rounding_cases:
    actual = rounded_threshold(
        sport, target, projection
    )
    assert actual == expected, (
        sport, target, projection, actual, expected
    )
    print(
        f"PASS: {sport} {target} "
        f"{projection} -> {actual}"
    )

print("\n=== STEP 3: QUALIFICATION ENGINE ===")

perfect = [9, 8, 11, 10, 8, 12, 9, 8, 10, 11]
nine = [7] + perfect[1:]
eight = [7, 7] + perfect[2:]

result = evaluate_pick("NBA", "AST", 9.3, perfect)
assert result["hits"] == 10
assert result["threshold"] == 8
assert all(result["game_hits"])
print("PASS: 10/10 qualification")

result = evaluate_pick("NBA", "AST", 9.3, nine)
assert result["hits"] == 9
assert result["game_hits"].count(False) == 1
print("PASS: 9/10 qualification")

assert evaluate_pick("NBA", "AST", 9.3, eight) is None
print("PASS: 8/10 excluded")

assert evaluate_pick(
    "NBA", "AST", 9.3, perfect[:9]
) is None
print("PASS: Insufficient history excluded")

assert evaluate_pick(
    "NBA", "AST", 9.3, [None] + perfect[1:]
) is None
print("PASS: Missing values excluded")

assert evaluate_pick(
    "NBA", "AST", 9.3, [6] * 10
) is None
print("PASS: No artificial threshold reduction")

result = evaluate_pick(
    "NFL", "receiving_yards", 83.72,
    [95, 88, 103, 82, 91, 80, 86, 112, 94, 89]
)
assert result["threshold"] == 80
assert result["hits"] == 10
print("PASS: NFL qualification")

result = evaluate_pick(
    "NFL", "rushing_yards", 13.88,
    [-2] + [15] * 9
)
assert result["hits"] == 9
print("PASS: Negative NFL yardage handled")

assert evaluate_pick(
    "NBA", "AST", 1.9, [2] * 10
) is None
print("PASS: Zero threshold excluded")

print("\n=== STEPS 2 AND 3 TESTS PASSED ===")
print("Rounding tests:", len(rounding_cases))
print("Qualification tests: 9")
print("Database modifications: NONE")
print("Model modifications: NONE")
print("Automatic training: DISABLED")
