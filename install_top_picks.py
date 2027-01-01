from pathlib import Path
import ast
import shutil
from datetime import datetime

path = Path("app.py")
source = path.read_text(encoding="utf-8-sig")

if 'elif page == "Top Picks":' not in source:

    anchor = '"NBA Player Predictions"\n    ],'

    if source.count(anchor) != 1:
        raise RuntimeError(
            "Navigation anchor not uniquely identified."
        )

    updated = source.replace(
        anchor,
        '"NBA Player Predictions",\n'
        '        "Top Picks"\n    ],',
        1,
    )

    updated += (
        '\n\nelif page == "Top Picks":\n'
        '    from top_picks.dashboard import render_top_picks\n'
        '    render_top_picks()\n'
    )

    ast.parse(updated)

    backup = path.with_suffix(
        "." + datetime.now().strftime(
            "%Y%m%d_%H%M%S"
        ) + ".bak"
    )

    shutil.copy2(path, backup)

    path.write_text(
        updated, encoding="utf-8"
    )

    print("Top Picks navigation: INSTALLED")
    print("Application backup:", backup)

else:
    print("Top Picks navigation: ALREADY INSTALLED")
