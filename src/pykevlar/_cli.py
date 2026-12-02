"""Native binary locator and sdist fallback fetcher for the standalone Rust+C `pykevlar` CLI."""

from __future__ import annotations

import hashlib
import io
import os
import platform
import shutil
import stat
import subprocess
import sys
import tarfile
import urllib.request
import webbrowser
from pathlib import Path

VERSION = "2.1.0"
RELEASE_BASE = os.environ.get("PYKEVLAR_RELEASE_CDN", "https://releases.pykevlar.com/latest")
PAID_SUBCOMMANDS = {"build", "gen", "key", "frontend"}


def _detect_target_triple() -> str:
    sys_name = platform.system().lower()
    machine = platform.machine().lower()
    if sys_name == "darwin" and machine in ("arm64", "aarch64"):
        return "aarch64-apple-darwin"
    if sys_name == "darwin" and machine in ("x86_64", "amd64"):
        return "x86_64-apple-darwin"
    if sys_name == "linux" and machine in ("x86_64", "amd64"):
        return "x86_64-unknown-linux-gnu"
    if sys_name == "linux" and machine in ("arm64", "aarch64"):
        return "aarch64-unknown-linux-gnu"
    raise RuntimeError(
        f"Unsupported platform ({sys_name}/{machine}). Visit https://pykevlar.com/docs for supported targets."
    )


def _ensure_executable(path: Path) -> Path:
    mode = path.stat().st_mode
    if not (mode & stat.S_IXUSR):
        path.chmod(mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return path


def _download_verified_binary() -> Path:
    triple = _detect_target_triple()
    cache_dir = Path(os.environ.get("PYKEVLAR_CACHE_DIR", Path.home() / ".cache" / "pykevlar" / f"v{VERSION}" / triple))
    bin_path = cache_dir / "pykevlar"
    if bin_path.is_file():
        return _ensure_executable(bin_path)

    tar_name = f"pykevlar-{triple}.tar.gz"
    tar_url = f"{RELEASE_BASE}/{tar_name}"
    sha_url = f"{tar_url}.sha256"

    sys.stderr.write(f"[pykevlar] Fetching native binary {tar_name} from {RELEASE_BASE}...\n")
    with urllib.request.urlopen(sha_url, timeout=20) as r:
        expected_sha = r.read().decode("utf-8").strip().split()[0].lower()
    with urllib.request.urlopen(tar_url, timeout=60) as r:
        tar_bytes = r.read()

    actual_sha = hashlib.sha256(tar_bytes).hexdigest().lower()
    if actual_sha != expected_sha:
        raise RuntimeError(f"SHA-256 mismatch for {tar_url}: expected {expected_sha}, got {actual_sha}")

    cache_dir.mkdir(parents=True, exist_ok=True)
    with tarfile.open(fileobj=io.BytesIO(tar_bytes), mode="r:gz") as tf:
        for member in tf.getmembers():
            if Path(member.name).name == "pykevlar" and member.isfile():
                extracted = tf.extractfile(member)
                if extracted is None:
                    continue
                tmp_path = cache_dir / "pykevlar.tmp"
                tmp_path.write_bytes(extracted.read())
                _ensure_executable(tmp_path)
                tmp_path.replace(bin_path)
                return bin_path

    raise RuntimeError(f"Archive {tar_name} did not contain `pykevlar` binary")


def get_binary_path() -> Path:
    bundled = Path(__file__).resolve().parent / "bin" / "pykevlar"
    if bundled.is_file():
        return _ensure_executable(bundled)
    return _download_verified_binary()


def _print_paid_upgrade_banner() -> None:
    sys.stderr.write(
        "\n"
        "  Unlock Full Source-Code & Anti-LLM Protection (25% off w/ LAUNCH25):\n"
        "  --------------------------------------------------------------------\n"
        "  * Starter Monthly ($6.75 Mo 1 · $9/mo, 1 dev) : https://pykevlar.com/buy/monthly?src=cli_gate\n"
        "  * Pro Annual      ($29.25/yr  · 3 devices)    : https://pykevlar.com/buy/pro?src=cli_gate\n"
        "  * Team + CI       ($59.25/yr  · 25 + Docker)  : https://pykevlar.com/buy/team?src=cli_gate\n"
        "  * Open checkout in browser                    : pykevlar upgrade monthly\n"
        "  * Free plain bundler ($0, no armor)           : add `--no-armor` to `pykevlar build`\n"
        "  (Instant offline Ed25519 key · Cancel anytime · 14-day refund guarantee)\n\n"
    )


def _run_upgrade_cmd(rest: list[str]) -> int:
    arg = rest[0].lower() if rest else "monthly"
    tier = "team" if arg == "team" else ("pro" if arg in ("pro", "annual", "year") else "monthly")
    url = f"https://pykevlar.com/buy/{tier}?src=cli_upgrade"
    print(f"\nPyKevlar {tier.capitalize()} Checkout (25% off Year 1 w/ LAUNCH25 auto-applied):")
    print(f"  -> {url}\n")
    print("After checkout, activate your workstation in one command:")
    print('  $ pykevlar register "PKA1-..."\n')
    try:
        if sys.platform in ("darwin", "win32") or os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY"):
            webbrowser.open(url)
    except Exception:
        pass
    return 0


def _handle_windows_cli(args: list[str]) -> int:
    sub = args[0] if args else ""
    if sub in ("-V", "--version", "version"):
        print(f"pykevlar {VERSION} (Windows host · native audit/MCP + WSL2/Docker compiler)")
        return 0
    if os.environ.get("PYKEVLAR_AUTO_WSL") == "1" and shutil.which("wsl"):
        return subprocess.call(["wsl", "pykevlar", *args])
    sys.stderr.write(
        f"\n  PyKevlar v{VERSION} on Windows\n"
        "  =============================\n"
        "  1. Audit this repo natively on Windows right now (50ms, $0 free):\n"
        "       pykevlar audit .\n\n"
        "  2. Compile & armor standalone Linux / Docker binaries from PowerShell:\n"
        '       wsl -e bash -lc "python3 -m pip install -U pykevlar && pykevlar build main.py -F"\n'
        '       docker run --rm -v "${PWD}:/app" -w /app python:3.12-slim bash -lc "pip install -q pykevlar && pykevlar build main.py -F"\n\n'
        "  3. Unlock ChaCha20 Vault + C BCC + Anti-LLM Stealth (25% off w/ LAUNCH25):\n"
        "       pykevlar upgrade monthly   # Starter $6.75 Mo 1 ($9/mo) · Pro $29.25/yr · Team $59.25/yr\n\n"
    )
    return 0 if sub in ("", "-h", "--help", "help") else 2


def _has_local_license() -> bool:
    if os.environ.get("PYKEVLAR_LICENSE", "").strip():
        return True
    home = Path.home()
    for candidate in (
        home / ".pykevlar" / "license.lic",
        home / ".config" / "pykevlar" / "license.lic",
        Path.cwd() / "pykevlar.lic",
    ):
        if candidate.is_file():
            return True
    return False


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else list(argv)
    if args and args[0] == "audit":
        from .auditor import run_cli_audit
        return run_cli_audit(args[1:])
    if args and args[0] == "mcp":
        from .mcp_server import main as run_mcp
        return run_mcp()
    if args and args[0] in ("upgrade", "buy", "pricing"):
        return _run_upgrade_cmd(args[1:])
    if sys.platform == "win32":
        return _handle_windows_cli(args)

    bin_path = get_binary_path()
    sub = args[0] if args else ""
    is_paid_attempt = (
        sub in PAID_SUBCOMMANDS
        and "--no-armor" not in args
        and "-h" not in args
        and "--help" not in args
    )
    if is_paid_attempt and not _has_local_license():
        proc = subprocess.run([str(bin_path), *args])
        if proc.returncode != 0:
            _print_paid_upgrade_banner()
        return proc.returncode

    os.execv(str(bin_path), [str(bin_path), *args])
    return 0
