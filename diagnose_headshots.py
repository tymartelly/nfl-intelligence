from database import get_connection

with get_connection() as conn:

    print("\nHEADSHOT COVERAGE")

    print(conn.execute("""
        SELECT
            season,
            COUNT(*) AS total_records,
            COUNT(NULLIF(TRIM(headshot_url), ''))
                AS records_with_headshots
        FROM player_stats
        GROUP BY season
        ORDER BY season DESC
    """).df().to_string(index=False))

    print("\nSAMPLE PLAYER HEADSHOTS")

    print(conn.execute("""
        SELECT DISTINCT
            player_display_name,
            position,
            headshot_url
        FROM player_stats
        WHERE season = 2026
            AND position IN ('QB', 'RB', 'WR', 'TE')
            AND headshot_url IS NOT NULL
        ORDER BY player_display_name
        LIMIT 15
    """).df().to_string(index=False))