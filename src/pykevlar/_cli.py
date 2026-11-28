"""Native binary locator and sdist fallback fetcher for the standalone Rust+C `pykevlar` CLI."""

from __future__ import annotations

import hashlib
import io
import os
import platform
import stat
import sys
import tarfile
import urllib.request
from pathlib import Path

VERSION = "2.0.2"
RELEASE_BASE = os.environ.get("PYKEVLAR_RELEASE_CDN", "https://releases.pykevlar.com/latest")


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


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else list(argv)
    if args and args[0] == "audit":
        from .auditor import run_cli_audit
        return run_cli_audit(args[1:])
    if args and args[0] == "mcp":
        from .mcp_server import main as run_mcp
        return run_mcp()
    bin_path = get_binary_path()
    os.execv(str(bin_path), [str(bin_path), *args])
    return 0
