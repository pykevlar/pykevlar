"""Native binary locator, zero-email 48h trial activator, and sdist fallback fetcher for `pykevlar`."""

from __future__ import annotations

import hashlib
import io
import json
import os
import platform
import stat
import subprocess
import sys
import tarfile
import urllib.error
import urllib.request
import webbrowser
from pathlib import Path

VERSION = "2.3.2"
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
    if sys_name == "windows" and machine in ("amd64", "x86_64"):
        return "x86_64-pc-windows-msvc"
    raise RuntimeError(
        f"Unsupported platform ({sys_name}/{machine}). Visit https://pykevlar.com/docs for supported targets."
    )


def _ensure_executable(path: Path) -> Path:
    if os.name != "nt":
        mode = path.stat().st_mode
        if not (mode & stat.S_IXUSR):
            path.chmod(mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return path


def _bin_filename() -> str:
    return "pykevlar.exe" if os.name == "nt" else "pykevlar"


def _download_verified_binary() -> Path:
    triple = _detect_target_triple()
    bname = _bin_filename()
    cache_dir = Path(os.environ.get("PYKEVLAR_CACHE_DIR", Path.home() / ".cache" / "pykevlar" / f"v{VERSION}" / triple))
    bin_path = cache_dir / bname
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
            if Path(member.name).name in ("pykevlar", "pykevlar.exe") and member.isfile():
                extracted = tf.extractfile(member)
                if extracted is None:
                    continue
                tmp_path = cache_dir / f"{bname}.tmp"
                tmp_path.write_bytes(extracted.read())
                _ensure_executable(tmp_path)
                tmp_path.replace(bin_path)
                return bin_path

    raise RuntimeError(f"Archive {tar_name} did not contain `{bname}` binary")


def get_binary_path() -> Path:
    bundled = Path(__file__).resolve().parent / "bin" / _bin_filename()
    if bundled.is_file():
        return _ensure_executable(bundled)
    return _download_verified_binary()


def _print_paid_upgrade_banner() -> None:
    sys.stderr.write(
        "\n"
        "  Unlock Full-Repo Compilation & Permanent Binaries (No Subscription!):\n"
        "  ---------------------------------------------------------------------\n"
        "  * Free 48h Full Pro Key ($0, no email/card) : pykevlar trial\n"
        "  * Founding Pro Lifetime ($19 ONCE · 3 dev)  : https://pykevlar.com/buy/lifetime?src=cli_gate\n"
        "  * Team + CI Lifetime    ($49 ONCE · 25+CI)  : https://pykevlar.com/buy/team-lifetime?src=cli_gate\n"
        "  * Open $19 Lifetime checkout in browser     : pykevlar upgrade\n"
        "  (Batch #1 Founding Offer · Permanent offline Ed25519 key · 14-day refund guarantee)\n\n"
    )


def _run_trial_cmd(rest: list[str]) -> int:
    arg = (rest[0] if rest else "").strip()
    if arg in ("-h", "--help"):
        print("\nUsage: pykevlar trial [optional-email@company.com]")
        print("  Issues and auto-activates an instant 48-hour Full Pro offline key (PKA1-...)")
        print("  with zero email or credit card required so you can benchmark your full repo.\n")
        return 0

    email = arg if "@" in arg else ""
    payload = json.dumps({"email": email, "src": "cli_trial_anon" if not email else "cli_trial"}).encode("utf-8")
    req = urllib.request.Request(
        "https://pykevlar.com/api/trial/request",
        data=payload,
        headers={"Content-Type": "application/json", "User-Agent": f"pykevlar-cli/{VERSION}"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        try:
            data = json.loads(exc.read().decode("utf-8"))
        except Exception:
            data = {"error": str(exc)}
        sys.stderr.write(f"\n[pykevlar] {data.get('message') or data.get('error')}\n")
        if data.get("upgrade_url"):
            sys.stderr.write(f"  -> https://pykevlar.com{data['upgrade_url']}\n\n")
        return 1
    except Exception as exc:
        sys.stderr.write(f"\n[pykevlar] Could not reach https://pykevlar.com/api/trial/request: {exc}\n")
        return 1

    code = (data.get("activation_code") or "").strip()
    print(f"\n✓ {data.get('message', 'Issued your 48-hour Full Pro key!')}")
    if code:
        print(f"  Activation Code: {code}")
        try:
            bin_path = get_binary_path()
            print("  Activating this workstation automatically...")
            reg = subprocess.run([str(bin_path), "register", code])
            if reg.returncode == 0:
                print("\n✓ 48h Full Pro Eval active! Compile & protect your full repo right now:")
                print("  pykevlar build main.py --protect app --enable-bcc --anti-llm -F -O dist")
                print("  (Ready to own forever? $19 Pro Lifetime: `pykevlar upgrade` | $49 Team+CI: `pykevlar upgrade team`)\n")
                return 0
        except Exception as exc:
            sys.stderr.write(f"  (Auto-activate note: {exc})\n")
        print(f'  Run: pykevlar register "{code}"')
    print("  Then build: pykevlar build main.py --protect app --enable-bcc --anti-llm -F -O dist\n")
    return 0


def _run_upgrade_cmd(rest: list[str], src: str = "cli_upgrade") -> int:
    arg = rest[0].lower() if rest else "lifetime"
    tier = "team-lifetime" if "team" in arg else ("monthly" if arg == "monthly" else "lifetime")
    url = f"https://pykevlar.com/buy/{tier}?src={src}"
    label = (
        "Team+CI Lifetime ($49 One-Time · 25 seats + Unlimited CI)"
        if tier == "team-lifetime"
        else ("Starter Monthly ($6.75/mo)" if tier == "monthly" else "Founding Pro Lifetime ($19 One-Time · 3 seats)")
    )
    print(f"\nPyKevlar {label} — No Recurring Subscription:")
    print(f"  -> {url}\n")
    print("After Stripe checkout (OceanEdge Cloud LLC · PYKEVLAR LIFETIME), activate in one command:")
    print('  $ pykevlar register "PKA1-..."\n')
    try:
        if sys.platform in ("darwin", "win32") or os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY"):
            webbrowser.open(url)
    except Exception:
        pass
    return 0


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


def _is_interactive_dev_terminal() -> bool:
    if os.environ.get("CI") or os.environ.get("GITHUB_ACTIONS") or os.environ.get("GITLAB_CI"):
        return False
    return bool(sys.stdin.isatty() and sys.stderr.isatty())


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else list(argv)
    if args and args[0] == "audit":
        from .auditor import run_cli_audit
        return run_cli_audit(args[1:])
    if args and args[0] == "mcp":
        from .mcp_server import main as run_mcp
        return run_mcp()
    if args and args[0] == "trial":
        return _run_trial_cmd(args[1:])
    if args and args[0] in ("upgrade", "buy", "pricing"):
        return _run_upgrade_cmd(args[1:])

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
            if _is_interactive_dev_terminal():
                sys.stderr.write(
                    "\n⚡ Activate a Free 48-Hour Full Pro Key now (no email/card) and finish this build? "
                    "[Y/n/u=$19 Pro / t=$49 Team]: "
                )
                sys.stderr.flush()
                try:
                    choice = sys.stdin.readline().strip().lower()
                except Exception:
                    choice = "n"
                if choice in ("", "y", "yes"):
                    if _run_trial_cmd([]) == 0:
                        retry = subprocess.run([str(bin_path), *args])
                        if retry.returncode == 0:
                            sys.stderr.write(
                                "\n★ Build sealed on 48h Pro Eval! Lock in permanent builds (Batch #1 · no subscription):\n"
                                "  $19 Pro Lifetime (once): `pykevlar upgrade`  |  $49 Team+CI Lifetime (once): `pykevlar upgrade team`\n\n"
                            )
                        return retry.returncode
                elif choice in ("u", "pro"):
                    return _run_upgrade_cmd(["lifetime"], src="cli_prompt_pro")
                elif choice in ("t", "team"):
                    return _run_upgrade_cmd(["team"], src="cli_prompt_team")
            _print_paid_upgrade_banner()
        return proc.returncode

    if os.name == "nt":
        return subprocess.call([str(bin_path), *args])
    os.execv(str(bin_path), [str(bin_path), *args])
    return 0
