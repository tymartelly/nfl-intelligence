from decimal import Decimal, InvalidOperation, ROUND_FLOOR

INCREMENTS = {
    "NFL": {
        "passing_yards": 25,
        "passing_attempts": 5,
        "rushing_yards": 10,
        "rushing_attempts": 1,
        "receiving_yards": 10,
        "receptions": 1,
    },
    "NBA": {
        "points": 5,
        "assists": 2,
        "rebounds": 2,
        "pra": 5,
        "three_pointers": 1,
        "steals": 1,
        "blocks": 1,
    },
}

ALIASES = {
    "pts": "points",
    "ast": "assists",
    "reb": "rebounds",
    "3pm": "three_pointers",
    "fg3m": "three_pointers",
    "stl": "steals",
    "blk": "blocks",
    "dd": "double_double",
    "td": "triple_double",
    "attempts": "passing_attempts",
    "carries": "rushing_attempts",
    "points_rebounds_assists": "pra",
}

BINARY_TARGETS = {"double_double", "triple_double"}


def normalize_target(target):
    key = str(target).strip().lower()
    key = key.replace("-", "_").replace(" ", "_")
    return ALIASES.get(key, key)


def numeric(value):
    if value is None or isinstance(value, bool):
        return None
    try:
        number = Decimal(str(value))
        return number if number.is_finite() else None
    except (InvalidOperation, ValueError, TypeError):
        return None


def rounded_threshold(sport, target, projection):
    sport = str(sport).upper()
    target = normalize_target(target)
    value = numeric(projection)

    if value is None or value <= 0:
        return None

    if sport == "NBA" and target in BINARY_TARGETS:
        # Binary projections need a verified probability
        # interpretation before they can qualify.
        return None

    increment = INCREMENTS.get(sport, {}).get(target)

    if increment is None:
        return None

    step = Decimal(increment)
    threshold = int(
        (value / step).to_integral_value(
            rounding=ROUND_FLOOR
        ) * step
    )

    return threshold if threshold > 0 else None


def evaluate_pick(sport, target, projection, last_ten):
    target = normalize_target(target)

    threshold = rounded_threshold(
        sport, target, projection
    )

    if threshold is None:
        return None

    if len(last_ten) != 10:
        return None

    values = [numeric(v) for v in last_ten]

    if any(v is None for v in values):
        return None

    # Negative yardage is valid in NFL game logs.
    negative_allowed = {
        "passing_yards",
        "rushing_yards",
        "receiving_yards",
    }

    if target not in negative_allowed:
        if any(v < 0 for v in values):
            return None

    game_hits = [v >= threshold for v in values]
    hits = sum(game_hits)

    if hits < 9:
        return None

    return {
        "sport": str(sport).upper(),
        "target": target,
        "projection": float(projection),
        "threshold": threshold,
        "hits": hits,
        "games": 10,
        "hit_rate": hits / 10,
        "qualification": f"{hits}/10",
        "game_values": [float(v) for v in values],
        "game_hits": game_hits,
        "last_10_average": float(sum(values) / 10),
        "last_10_minimum": float(min(values)),
        "last_10_maximum": float(max(values)),
        "projection_cushion": (
            float(projection) - threshold
        ),
    }
