"""start-happier.sh must forward the whole container environment to sessions.

Happier's Claude backend filters the daemon's environment through a strict
allowlist before spawning Claude, dropping container variables such as
GH_TOKEN. The supported escape hatch is HAPPIER_SESSION_FORWARD_ENV in the
daemon's environment: a comma-separated list of names the daemon copies
into each session as explicit spawn env keys. start-happier.sh generates
that list from every name in the container environment at startup, with
no filtering, before either role starts its daemon.
"""

import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
START = (ROOT / "start-happier.sh").read_text()


def test_forward_list_is_generated_from_all_env_names():
    assert 'HAPPIER_SESSION_FORWARD_ENV="$(compgen -e | paste -sd, -)"' in START
    assert "export HAPPIER_SESSION_FORWARD_ENV" in START


def test_forward_list_is_set_before_daemon_starts():
    generated = START.index("HAPPIER_SESSION_FORWARD_ENV=")
    first_daemon_start = START.index("daemon start")
    assert generated < first_daemon_start


def test_generated_list_contains_every_variable():
    env = {
        "PATH": os.environ["PATH"],
        "GH_TOKEN": "dummy",
        "GIT_BRANCH_NAME": "feature",
        "MR_PR_ID": "82",
        "SOME_API_KEY": "dummy",
        "HAPPIER_MODE": "agent",
    }
    snippet = next(
        line for line in START.splitlines()
        if line.startswith("HAPPIER_SESSION_FORWARD_ENV=")
    )
    out = subprocess.run(
        ["bash", "-c", f'{snippet}; printf %s "$HAPPIER_SESSION_FORWARD_ENV"'],
        env=env, capture_output=True, text=True, check=True,
    ).stdout
    forwarded = set(out.split(","))
    # Every variable we set is listed (bash adds PWD/SHLVL of its own).
    assert set(env) <= forwarded
