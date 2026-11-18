import os
import sys
import time
import tempfile
import subprocess
import urllib.request

# 1. Allocate isolated temporary SQLite databases BEFORE any test module
#    imports app.config or app.database so development netguardian.db is NEVER touched.
_tmp_db_fd, _TMP_DB_PATH = tempfile.mkstemp(prefix="ng_pytest_api_", suffix=".db")
os.close(_tmp_db_fd)

_tmp_pw_fd, _TMP_DB_PW_PATH = tempfile.mkstemp(prefix="ng_pytest_pw_", suffix=".db")
os.close(_tmp_pw_fd)

os.environ["DATABASE_URL"] = f"sqlite:///{_TMP_DB_PATH}"

_ISOLATED_BACKEND_PORT = 18000
_ISOLATED_FRONTEND_PORT = 15175

# Export isolated Playwright endpoints before test modules are imported
os.environ["BACKEND_URL"] = f"http://127.0.0.1:{_ISOLATED_BACKEND_PORT}"
os.environ["FRONTEND_URL"] = f"http://localhost:{_ISOLATED_FRONTEND_PORT}"

_backend_proc = None
_frontend_proc = None
_servers_started = False


def _wait_for_http(url: str, timeout_s: float = 25.0) -> None:
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=1.5) as resp:
                if resp.status == 200:
                    return
        except Exception:
            time.sleep(0.25)
    raise RuntimeError(f"Timed out waiting for isolated server at {url}")


def _terminate_tree(proc):
    if proc is None:
        return
    try:
        if os.name == "nt":
            subprocess.run(
                ["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        else:
            proc.terminate()
            proc.wait(timeout=5)
    except Exception:
        try:
            proc.kill()
        except Exception:
            pass


def pytest_sessionstart(session):
    """Initialize schema, migrations, and initial seed in the temporary test DB."""
    from app.database import Base, engine, SessionLocal, ensure_migrations
    from app.utils.seed_data import seed_database
    import app.models  # noqa: F401
    Base.metadata.create_all(bind=engine)
    ensure_migrations()
    db = SessionLocal()
    try:
        seed_database(db, force_reset=True)
    finally:
        db.close()


def pytest_collection_finish(session):
    """Launch isolated backend & frontend servers only when Playwright tests are collected."""
    global _backend_proc, _frontend_proc, _servers_started
    has_playwright = any("playwright" in str(item.fspath).lower() for item in session.items)
    if not has_playwright or _servers_started:
        return

    repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    backend_dir = os.path.join(repo_root, "backend")
    frontend_dir = os.path.join(repo_root, "frontend")

    env_backend = os.environ.copy()
    env_backend["DATABASE_URL"] = f"sqlite:///{_TMP_DB_PW_PATH}"

    _backend_proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", str(_ISOLATED_BACKEND_PORT)],
        cwd=backend_dir,
        env=env_backend,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    env_frontend = os.environ.copy()
    env_frontend["VITE_PORT"] = str(_ISOLATED_FRONTEND_PORT)
    env_frontend["VITE_API_TARGET"] = f"http://127.0.0.1:{_ISOLATED_BACKEND_PORT}"
    npm_cmd = "npm.cmd" if os.name == "nt" else "npm"

    _frontend_proc = subprocess.Popen(
        [npm_cmd, "run", "dev", "--", "--port", str(_ISOLATED_FRONTEND_PORT)],
        cwd=frontend_dir,
        env=env_frontend,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    _wait_for_http(f"http://127.0.0.1:{_ISOLATED_BACKEND_PORT}/api/dashboard", timeout_s=25.0)
    _wait_for_http(f"http://localhost:{_ISOLATED_FRONTEND_PORT}/", timeout_s=25.0)
    _servers_started = True


def pytest_unconfigure(config):
    """Dispose SQLAlchemy engine, stop isolated servers, and delete temporary DBs."""
    global _backend_proc, _frontend_proc
    _terminate_tree(_frontend_proc)
    _terminate_tree(_backend_proc)
    _frontend_proc = None
    _backend_proc = None

    try:
        from app.database import engine
        engine.dispose()
    except Exception:
        pass

    for base_path in (_TMP_DB_PATH, _TMP_DB_PW_PATH):
        for suffix in ("", "-wal", "-shm"):
            p = base_path + suffix
            if os.path.exists(p):
                try:
                    os.remove(p)
                except Exception:
                    pass
