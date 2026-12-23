"""Static guards on start-happier.sh startup behaviour.

The relay server readiness wait must stay generous: on a loaded/slow node
(or first start with SQLite migrations to apply) happier-server can take
well over 30s to open its port, and timing out exits start-happier.sh
before the TLS tunnel and daemon start, leaving a half-started stack.
"""

import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
START_HAPPIER = (REPO_ROOT / "start-happier.sh").read_text()


def test_server_readiness_timeout_is_300_seconds():
    match = re.search(r"MAX_RETRIES=(\d+)", START_HAPPIER)
    assert match is not None
    # One retry per second (sleep 1 in the wait loop).
    assert int(match.group(1)) == 300
