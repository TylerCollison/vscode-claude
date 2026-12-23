"""The Happier payload cache must live outside /config.

/config is the linuxserver persistence path and is routinely bind-mounted.
When the pre-cached happier-server payload and ui-web bundle lived under
/config/.cache, a bind mount over /config shadowed them: the offline-first
wrapper still found a server payload in the mounted volume but no ui-web
bundle, so it started the server with no HAPPIER_SERVER_UI_DIR and the
server served its "Happier UI is not built" landing page.

These are static guards on the Dockerfile and startup script so the cache
cannot drift back under /config. They do not build the image.
"""

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
DOCKERFILE = (REPO_ROOT / "Dockerfile").read_text()
START_HAPPIER = (REPO_ROOT / "start-happier.sh").read_text()


def test_cache_dir_is_outside_config():
    assert "ENV HAPPIER_CACHE_DIR=/opt/happier-cache" in DOCKERFILE


def test_no_cache_paths_under_config():
    assert "/config/.cache" not in DOCKERFILE
    assert "/config/.cache" not in START_HAPPIER


def test_precache_and_wrapper_use_image_cache():
    # Pre-cache step downloads into, and verifies, the image-owned cache.
    assert "rm -rf /opt/happier-cache/happier/server" in DOCKERFILE
    assert "find /opt/happier-cache/happier/ui-web" in DOCKERFILE
    # The offline-first wrapper defaults to the same cache even when the
    # container environment did not reach the invocation.
    assert 'CACHE_ROOT="${HAPPIER_CACHE_DIR:-/opt/happier-cache}"' in DOCKERFILE


def test_migrations_fallback_reads_image_cache():
    assert "${HAPPIER_CACHE_DIR:-/opt/happier-cache}/happier/server" in START_HAPPIER
