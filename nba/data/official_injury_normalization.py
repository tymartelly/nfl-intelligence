import hashlib
import json
import re
import unicodedata
from pathlib import Path

import duckdb
import pandas as pd
from pypdf import PdfReader

SEASON = "2026-27"

ROOT = Path("data/nba/reports")
CONTEXT = ROOT / "nba19_context"

STATUSES = (
    "Available",
    "Out",
    "Questionable",
    "Doubtful",
    "Probable",
)

def fingerprint(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(
            f, "sha256"
        ).hexdigest().upper()


def normalize(value):

    value = unicodedata.normalize(
        "NFKD", str(value)
    )

    return re.sub(
        r"[^a-z0-9]",
        "",
        value.lower(),
    )


def normalize_player(value):

    parts = str(value).split(",", 1)

    if len(parts) == 2:
        value = parts[1] + " " + parts[0]

    return normalize(value)


def parse_report(pdf, teams):

    team_codes = set(teams["abbreviation"])

    aliases = {
        normalize(row.team_name): row.abbreviation
        for row in teams.itertuples(index=False)
    }

    aliases.update({
        "laclippers": "LAC",
        "losangelesclippers": "LAC",
        "portlandtrailblazers": "POR",
    })

    # Match team names even when the PDF inserts
    # irregular spaces between letters or words.
    team_patterns = [
        (
            re.compile(
                r"(?<![A-Za-z])"
                + r"\s*".join(map(re.escape, name))
                + r"(?![A-Za-z])",
                re.IGNORECASE,
            ),
            code,
        )
        for name, code in sorted(
            aliases.items(),
            key=lambda item: -len(item[0])
        )
    ]

    status_pattern = re.compile(
        r"\s{2,}("
        + "|".join(STATUSES)
        + r")(?=\s|$)",
        re.IGNORECASE,
    )

    date_pattern = re.compile(
        r"\b\d{1,2}/\d{1,2}/(?:2026|2027)\b"
    )

    matchup_pattern = re.compile(
        r"\b([A-Z]{2,3})@([A-Z]{2,3})\b"
    )

    submission_pattern = re.compile(
        r"NOT\s+YET\s+SUBMITTED",
        re.IGNORECASE,
    )

    records = []
    submissions = []
    errors = []

    date = None
    matchup = None
    team = None

    for number, page in enumerate(
        PdfReader(str(pdf)).pages, start=1
    ):

        text = page.extract_text(
            extraction_mode="layout"
        ) or ""

        lines = text.splitlines()

        headers = [
            i for i, line in enumerate(lines)
            if re.search(
                r"Injury\s+Report:",
                line,
                re.IGNORECASE,
            )
        ]

        if not headers:
            raise ValueError(
                f"Missing page header: {number}"
            )

        if headers[0] > len(lines) / 2:
            lines.reverse()

        for line in lines:

            if not line.strip():
                continue

            if re.search(
                r"Injury\s+Report:",
                line,
                re.IGNORECASE,
            ):
                continue

            dm = date_pattern.search(line)

            if dm:
                new_date = pd.Timestamp(
                    dm.group()
                ).date()

                if new_date != date:
                    matchup = None
                    team = None

                date = new_date

            gm = matchup_pattern.search(line)

            if gm:
                matchup = gm.groups()
                team = None

                if not set(matchup).issubset(
                    team_codes
                ):
                    raise ValueError(
                        f"Unknown matchup: {matchup}"
                    )

            sm = status_pattern.search(line)
            ns = submission_pattern.search(line)

            if sm:
                prefix = line[:sm.start()]
            elif ns:
                prefix = line[:ns.start()]
            else:
                prefix = line

            # Remove known schedule fields.
            prefix = date_pattern.sub("", prefix)
            prefix = matchup_pattern.sub("", prefix)

            prefix = re.sub(
                r"\d{1,2}:\d{2}\s*"
                r"(?:AM|PM)?\s*\(ET\)",
                "",
                prefix,
                flags=re.IGNORECASE,
            )

            # Recognize team headings without relying
            # on exact PDF column spacing.
            for pattern, code in team_patterns:

                match = pattern.search(prefix)

                if not match:
                    continue

                # A team heading must precede the
                # player-name portion of the row.
                comma = prefix.find(",")

                if comma >= 0 and match.start() > comma:
                    continue

                team = code

                prefix = (
                    prefix[:match.start()]
                    + prefix[match.end():]
                )

                break

            if not sm and not ns:
                continue

            if (
                date is None
                or matchup is None
                or team not in matchup
            ):

                errors.append({
                    "page": number,
                    "line": line.strip(),
                    "reason": "UNRESOLVED_GAME_CONTEXT",
                })

                continue

            context = {
                "game_date": date,
                "away": matchup[0],
                "home": matchup[1],
                "team": team,
                "page": number,
            }

            if ns:

                submissions.append({
                    **context,
                    "submission_status":
                        "NOT_SUBMITTED",
                })

                continue

            # Collapse spacing without discarding
            # portions of the player's name.
            name = " ".join(prefix.split())

            if (
                name.count(",") != 1
                or not all(
                    part.strip()
                    for part in name.split(",")
                )
            ):

                errors.append({
                    "page": number,
                    "line": line.strip(),
                    "reason": "PLAYER_NAME_UNRESOLVED",
                })

                continue

            records.append({
                **context,
                "reported_name": name,
                "name_key": normalize_player(name),
                "status": sm.group(1).upper(),
                "reason_excerpt":
                    line[sm.end():].strip(),
            })

    columns = [
        "game_date", "away", "home", "team",
        "page", "reported_name", "name_key",
        "status", "reason_excerpt",
    ]

    return (
        pd.DataFrame(records, columns=columns),
        pd.DataFrame(submissions),
        pd.DataFrame(errors),
    )



def run():

    working = json.loads(
        (ROOT / "nba13_working_database.json")
        .read_text(encoding="utf-8")
    )

    source = json.loads(
        (CONTEXT / "report.json")
        .read_text(encoding="utf-8")
    )["injury_report"]

    database = Path(working["database"])
    pdf = Path(source["pdf"])

    before = fingerprint(database)

    assert before == working[
        "database_sha256"
    ].upper()

    assert fingerprint(pdf) == source[
        "sha256"
    ].upper()

    report_time = pd.Timestamp(
        source["filename_timestamp_utc"]
    )

    retrieved_at = pd.Timestamp(
        source["retrieved_at"]
    )

    assert report_time <= retrieved_at

    with duckdb.connect(
        str(database), read_only=True
    ) as conn:

        teams = conn.execute("""
            SELECT team_id, abbreviation, team_name
            FROM nba_teams
        """).df()

        players = conn.execute("""
            SELECT player_id, player_name
            FROM nba_players
            WHERE retrieved_at <= ?
        """, [retrieved_at.to_pydatetime()]).df()

        schedule = conn.execute("""
            SELECT
                s.game_id,
                s.game_date,
                s.scheduled_tipoff_utc,
                s.game_status,
                s.home_team_id,
                s.away_team_id,
                h.abbreviation AS home,
                a.abbreviation AS away
            FROM nba_schedule s
            JOIN nba_teams h
              ON s.home_team_id = h.team_id
            JOIN nba_teams a
              ON s.away_team_id = a.team_id
            WHERE s.season = ?
              AND s.retrieved_at <= ?
        """, [
            SEASON,
            retrieved_at.to_pydatetime(),
        ]).df()

        roster = conn.execute("""
            SELECT DISTINCT
                r.player_id,
                r.team_id
            FROM nba_roster_snapshots r
            JOIN (
                SELECT team_id,
                       MAX(retrieved_at) AS latest
                FROM nba_roster_snapshots
                WHERE season = ?
                  AND retrieved_at <= ?
                GROUP BY team_id
            ) x
              ON r.team_id = x.team_id
             AND r.retrieved_at = x.latest
            WHERE r.season = ?
        """, [
            SEASON,
            retrieved_at.to_pydatetime(),
            SEASON,
        ]).df()

    raw, submissions, parse_errors = parse_report(
        pdf, teams
    )


    assert not raw.empty

    if not parse_errors.empty:
        parse_errors.to_csv(
            CONTEXT / "injury_parse_errors.csv",
            index=False,
        )

        raise ValueError(
            f"Injury parsing blocked: "
            f"{len(parse_errors)} unresolved rows"
        )


    schedule["game_date"] = pd.to_datetime(
        schedule["game_date"]
    ).dt.date

    assert not schedule.duplicated([
        "game_date", "away", "home"
    ]).any()

    players["name_key"] = players[
        "player_name"
    ].map(normalize)

    roster = roster.merge(
        players,
        on="player_id",
        validate="many_to_one",
    ).merge(
        teams[["team_id", "abbreviation"]],
        on="team_id",
        validate="many_to_one",
    )

    raw = raw.merge(
        schedule,
        on=["game_date", "away", "home"],
        how="left",
        validate="many_to_one",
    )

    results = []

    for row in raw.to_dict("records"):

        matches = roster[
            roster["name_key"].eq(row["name_key"])
            & roster["abbreviation"].eq(row["team"])
        ]

        row["player_id"] = None
        row["identity_status"] = "UNMATCHED"

        if len(matches) == 1:

            row["player_id"] = int(
                matches.iloc[0]["player_id"]
            )

            row["identity_status"] = "MATCHED"

        elif len(matches) > 1:
            row["identity_status"] = "AMBIGUOUS"

        elif players["name_key"].eq(
            row["name_key"]
        ).any():

            row["identity_status"] = (
                "TEAM_AFFILIATION_CONFLICT"
            )

        tipoff = pd.to_datetime(
            row["scheduled_tipoff_utc"],
            utc=True,
        )

        row["pregame_eligible"] = bool(
            row["identity_status"] == "MATCHED"
            and pd.notna(tipoff)
            and row["game_status"] == 1
            and report_time < tipoff
            and retrieved_at < tipoff
        )

        row["season"] = SEASON
        row["source"] = "OFFICIAL_NBA_PDF"
        row["source_sha256"] = source["sha256"]
        row["report_timestamp_utc"] = report_time
        row["retrieved_at"] = retrieved_at

        row["historical_training_eligible"] = False

        results.append(row)

    output = pd.DataFrame(results)

    matched = output[
        output["identity_status"].eq("MATCHED")
    ]

    conflicts = matched.groupby(
        ["game_id", "player_id"]
    )["status"].nunique()

    conflicts = set(
        conflicts[conflicts > 1].index
    )

    for index, row in output.iterrows():

        if (
            row["game_id"],
            row["player_id"],
        ) in conflicts:

            output.loc[
                index, "pregame_eligible"
            ] = False

            output.loc[
                index, "identity_status"
            ] = "STATUS_CONFLICT"

    eligible = output[
        output["pregame_eligible"]
    ].drop_duplicates(
        ["game_id", "player_id"]
    ).copy()

    assert eligible["game_id"].str.startswith(
        "00226"
    ).all()

    assert not eligible[
        "historical_training_eligible"
    ].any()

    eligible["confirmed_out"] = (
        eligible["status"].eq("OUT")
    )

    eligible["availability_uncertain"] = (
        eligible["status"].isin([
            "QUESTIONABLE",
            "DOUBTFUL",
            "PROBABLE",
        ])
    )

    eligible["minutes_restriction"] = pd.NA

    output.to_csv(
        CONTEXT / "official_injury_normalized.csv",
        index=False,
    )

    eligible.to_csv(
        CONTEXT / "official_pregame_availability.csv",
        index=False,
    )

    eligible[
        eligible["confirmed_out"]
    ].to_csv(
        CONTEXT / "confirmed_teammate_absences.csv",
        index=False,
    )

    output[
        ~output["pregame_eligible"]
    ].to_csv(
        CONTEXT / "injury_quarantine.csv",
        index=False,
    )

    submissions.to_csv(
        CONTEXT / "team_submission_status.csv",
        index=False,
    )

    parse_errors.to_csv(
        CONTEXT / "injury_parse_errors.csv",
        index=False,
    )

    assert fingerprint(database) == before

    summary = {
        "status": "OFFICIAL_INJURY_NORMALIZATION_COMPLETE",
        "season": SEASON,
        "parsed_records": len(output),
        "parse_errors": len(parse_errors),
        "identity_status_counts": {
            str(k): int(v)
            for k, v in output[
                "identity_status"
            ].value_counts().items()
        },
        "pregame_eligible_records": len(eligible),
        "pregame_status_counts": {
            str(k): int(v)
            for k, v in eligible[
                "status"
            ].value_counts().items()
        },
        "confirmed_absences": int(
            eligible["confirmed_out"].sum()
        ),
        "teams_not_submitted": len(submissions),
        "historical_training_eligible": False,
        "minutes_restrictions_verified": False,
        "database_unchanged": True,
        "strict_training_approved": False,
        "model_training_performed": False,
    }

    (CONTEXT / "normalization_report.json").write_text(
        json.dumps(summary, indent=2),
        encoding="utf-8",
    )

    print(json.dumps(summary, indent=2))

    print("\n===== PREGAME AVAILABILITY =====")

    print(eligible[[
        "game_id",
        "team",
        "reported_name",
        "status",
    ]].to_string(index=False))

    print("\n===== TEAMS NOT SUBMITTED =====")
    print(submissions.to_string(index=False))

    print("\n===== IDENTITY EXCEPTIONS =====")

    print(output[
        output["identity_status"] != "MATCHED"
    ][[
        "team",
        "reported_name",
        "identity_status",
    ]].to_string(index=False))


if __name__ == "__main__":
    run()
