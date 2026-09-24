#!/usr/bin/env python3
"""ThreatLens one-command launcher.

Sets up the backend venv + deps and the frontend deps if needed, then starts
BOTH servers together and opens the dashboard in your browser.

    python run.py            # first run: installs everything, then starts
    python run.py --no-open  # don't auto-open the browser
    python run.py --skip-install   # skip dependency checks (faster restarts)

Stop everything with Ctrl+C.
"""
from __future__ import annotations

import argparse
import os
import platform
import shutil
import subprocess
import sys
import threading
import time
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BACKEND = ROOT / "backend"
FRONTEND = ROOT / "frontend"
IS_WIN = platform.system() == "Windows"

BACKEND_URL = "http://localhost:8000"
FRONTEND_URL = "http://localhost:5173"


def c(txt, code):  # tiny colour helper
    return f"\033[{code}m{txt}\033[0m"


def info(m): print(c("[ThreatLens] ", "36") + m)
def warn(m): print(c("[ThreatLens] ", "33") + m)
def err(m):  print(c("[ThreatLens] ", "31") + m)


def venv_python() -> Path:
    return BACKEND / "venv" / ("Scripts" if IS_WIN else "bin") / ("python.exe" if IS_WIN else "python")


def find_base_python() -> str:
    """Prefer Python 3.12/3.11 (ML wheels); fall back to current interpreter."""
    candidates = []
    if IS_WIN:
        for v in ("3.12", "3.11"):
            candidates.append(["py", f"-{v}"])
    else:
        for name in ("python3.12", "python3.11"):
            if shutil.which(name):
                candidates.append([name])
    for cmd in candidates:
        try:
            out = subprocess.run(cmd + ["--version"], capture_output=True, text=True)
            if out.returncode == 0:
                return cmd
        except Exception:
            continue
    warn("Python 3.12 not found — using current Python. If ML libraries fail to "
         "install, install Python 3.12 and re-run.")
    return [sys.executable]


def setup_backend(skip_install: bool):
    vpy = venv_python()
    if not vpy.exists():
        base = find_base_python()
        info("Creating backend virtual environment (Python 3.12 preferred)…")
        subprocess.run(base + ["-m", "venv", str(BACKEND / "venv")], check=True)
    if not skip_install:
        info("Installing backend dependencies (first run can take a few minutes)…")
        subprocess.run([str(vpy), "-m", "pip", "install", "-q", "--upgrade", "pip"],
                       cwd=BACKEND)
        subprocess.run([str(vpy), "-m", "pip", "install", "-q", "-r", "requirements.txt"],
                       cwd=BACKEND, check=True)
    return vpy


def setup_frontend(skip_install: bool):
    if shutil.which("npm") is None:
        err("npm not found. Install Node.js (https://nodejs.org) and re-run.")
        sys.exit(1)
    if not skip_install and not (FRONTEND / "node_modules").exists():
        info("Installing frontend dependencies (first run)…")
        subprocess.run(["npm", "install"], cwd=FRONTEND, shell=IS_WIN, check=True)


def stream(proc, tag, colour):
    for line in iter(proc.stdout.readline, ""):
        if line:
            print(c(f"[{tag}] ", colour) + line.rstrip())


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-open", action="store_true")
    ap.add_argument("--skip-install", action="store_true")
    args = ap.parse_args()

    info("Starting ThreatLens…")
    vpy = setup_backend(args.skip_install)
    setup_frontend(args.skip_install)

    env = os.environ.copy()
    backend = subprocess.Popen(
        [str(vpy), "-m", "uvicorn", "app.main:app", "--port", "8000"],
        cwd=BACKEND, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        text=True, bufsize=1,
    )
    frontend = subprocess.Popen(
        ["npm", "run", "dev"], cwd=FRONTEND, shell=IS_WIN,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1,
    )

    threading.Thread(target=stream, args=(backend, "backend", "36"), daemon=True).start()
    threading.Thread(target=stream, args=(frontend, "frontend", "35"), daemon=True).start()

    info(f"Backend  → {BACKEND_URL}/docs")
    info(f"Frontend → {FRONTEND_URL}")
    info("Press Ctrl+C to stop both.\n")

    if not args.no_open:
        def opener():
            time.sleep(6)
            webbrowser.open(FRONTEND_URL)
        threading.Thread(target=opener, daemon=True).start()

    try:
        while True:
            if backend.poll() is not None:
                err("Backend stopped. See logs above."); break
            if frontend.poll() is not None:
                err("Frontend stopped. See logs above."); break
            time.sleep(1)
    except KeyboardInterrupt:
        info("\nShutting down…")
    finally:
        for p in (frontend, backend):
            try:
                p.terminate()
            except Exception:
                pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
