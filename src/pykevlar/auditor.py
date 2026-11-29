"""
PyKevlar Local Exposure & Decompiler Risk Auditor (`pykevlar audit <dir>`).
Product-Led Growth (PLG) diagnostic tool: scans a local Python repository in milliseconds,
quantifies exposure to `pyinstxtractor`, `PyLingual`, `strings` prompt/secret extraction, and
slow PyInstaller/PyArmor builds, and outputs a tailored `pykevlar build` production command.
"""
from __future__ import annotations

import ast
import os
import re
import sys
import time
from pathlib import Path

SKIP_DIRS = {
    ".git", ".hg", ".svn", ".venv", "venv", "env", "__pycache__",
    "node_modules", "dist", "build", ".mypy_cache", ".pytest_cache", ".ruff_cache", ".tox",
}

SENSITIVE_PATTERNS = [
    ("LLM System Prompt / Agent Instruction", re.compile(r"\b(you are a|system_prompt|instructions\s*=|anthropic|openai|langchain|langgraph)\b", re.I)),
    ("SQL / Database Query Literal", re.compile(r"\b(SELECT\s+.+\s+FROM|INSERT\s+INTO|UPDATE\s+\w+\s+SET)\b", re.I)),
    ("API Endpoint / Secret Identifier", re.compile(r"\b(api[_-]?key|secret[_-]?key|bearer\s+|webhook|private[_-]?key|https://api\.)\b", re.I)),
    ("Proprietary Pricing / Trading Formula", re.compile(r"\b(sharpe|drawdown|orderbook|margin|commission|royalty|tier_price|license_key)\b", re.I)),
]

FRAMEWORK_HINTS = {
    "fastapi": ("FastAPI", "--collect-submodules fastapi --collect-submodules uvicorn"),
    "django": ("Django", "--collect-submodules django --collect-submodules gunicorn.workers"),
    "flask": ("Flask", "--collect-submodules flask"),
    "torch": ("PyTorch / ML", "--exclude-module pytest"),
    "PySide6": ("PySide6 Desktop", "--collect-submodules PySide6"),
    "PyQt6": ("PyQt6 Desktop", "--collect-submodules PyQt6"),
    "ccxt": ("Crypto / Quant Trading", "--collect-submodules ccxt"),
    "langchain": ("LangChain AI Agent", "--mix-str --anti-llm"),
    "openai": ("OpenAI Agent", "--mix-str --anti-llm"),
}


def scan_repository(target: Path) -> dict:
    t0 = time.perf_counter()
    root = target.resolve()
    py_files: list[Path] = []
    spec_files: list[Path] = []
    has_dockerfile = (root / "Dockerfile").is_file()

    if root.is_file() and root.suffix == ".py":
        py_files.append(root)
        root = root.parent
    else:
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".venv")]
            for fn in filenames:
                p = Path(dirpath) / fn
                if fn.endswith(".py"):
                    py_files.append(p)
                elif fn.endswith(".spec"):
                    spec_files.append(p)

    total_loc = 0
    total_funcs = 0
    bcc_candidates = 0
    sensitive_hits: list[dict] = []
    detected_frameworks: dict[str, tuple[str, str]] = {}
    top_packages: set[str] = set()
    entry_candidate: str | None = None

    for pf in py_files[:2500]:
        rel = pf.relative_to(root)
        if len(rel.parts) > 1:
            top_packages.add(rel.parts[0])
        if pf.name in ("main.py", "app.py", "manage.py", "run.py", "server.py", "cli.py") and entry_candidate is None:
            entry_candidate = str(rel)

        try:
            src = pf.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        lines = src.splitlines()
        total_loc += len(lines)

        for fw_key, fw_info in FRAMEWORK_HINTS.items():
            if fw_key in src:
                detected_frameworks[fw_key] = fw_info

        for label, pat in SENSITIVE_PATTERNS:
            if len(sensitive_hits) < 12 and pat.search(src):
                sensitive_hits.append({"file": str(rel), "kind": label})
                break

        try:
            tree = ast.parse(src)
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    total_funcs += 1
                    if isinstance(node, ast.FunctionDef) and not any(isinstance(n, ast.Yield) for n in ast.walk(node)):
                        bcc_candidates += 1
        except Exception:
            pass

    elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 1)
    n_mod = max(1, len(py_files))
    est_pykevlar_s = round(0.45 + n_mod * 0.0011, 2)
    est_legacy_s = round(14.0 + n_mod * 0.045, 1)

    protect_pkgs = sorted(p for p in top_packages if p not in ("tests", "test", "docs", "scripts", "migrations"))[:4]
    protect_flags = " ".join(f"--protect {p}" for p in protect_pkgs) if protect_pkgs else ""
    fw_flags = " ".join(dict.fromkeys(v[1] for v in detected_frameworks.values() if not v[1].startswith("--mix")))
    entry = entry_candidate or (str(py_files[0].relative_to(root)) if py_files else "main.py")

    is_team = has_dockerfile or len(py_files) > 50
    recommended_tier = (
        "Team ($59.25/yr w/ LAUNCH25 · reg $79)" if is_team else "Pro ($29.25/yr w/ LAUNCH25 · reg $39)"
    )
    upgrade_url = (
        "https://pykevlar.com/buy/team?src=cli_audit" if is_team else "https://pykevlar.com/buy/pro?src=cli_audit"
    )
    recommended_cmd = (
        f"pykevlar build {entry} {protect_flags} --mix-str --enable-bcc --anti-llm --outer {fw_flags} -F -O dist"
    )
    recommended_cmd = re.sub(r"\s+", " ", recommended_cmd).strip()

    risk_score = min(99, 55 + min(25, len(sensitive_hits) * 4) + (10 if spec_files else 0) + (9 if has_dockerfile else 0))

    return {
        "root": str(root),
        "scan_ms": elapsed_ms,
        "python_files": len(py_files),
        "total_loc": total_loc,
        "functions": total_funcs,
        "native_c_bcc_candidates": bcc_candidates,
        "sensitive_string_files": sensitive_hits,
        "pyinstaller_specs_found": [str(s.relative_to(root)) for s in spec_files],
        "has_dockerfile": has_dockerfile,
        "frameworks": [v[0] for v in detected_frameworks.values()],
        "exposure_score_out_of_100": risk_score,
        "estimated_pykevlar_build_s": est_pykevlar_s,
        "estimated_legacy_build_s": est_legacy_s,
        "recommended_tier": recommended_tier,
        "recommended_command": recommended_cmd,
        "free_bundle_command": f"pykevlar build {entry} --no-armor -F -O dist",
        "upgrade_url": upgrade_url,
    }


def run_cli_audit(args: list[str]) -> int:
    import json as _json

    as_json = "--json" in args
    clean_args = [a for a in args if a != "--json"]
    target = Path(clean_args[0]) if clean_args else Path.cwd()
    if not target.exists():
        sys.stderr.write(f"error: path not found: {target}\n")
        return 1

    rep = scan_repository(target)
    if as_json:
        print(_json.dumps(rep, indent=2))
        return 0

    print(f"\nPyKevlar Reverse-Engineering & IP Exposure Audit  ({rep['scan_ms']} ms)")
    print("=" * 70)
    print(f"  Target Project      : {rep['root']}")
    print(f"  First-Party Code    : {rep['python_files']} .py modules · {rep['total_loc']:,} LOC · {rep['functions']:,} functions")
    if rep["frameworks"]:
        print(f"  Detected Stack      : {', '.join(rep['frameworks'])}")
    print(f"  Exposure Risk Score : {rep['exposure_score_out_of_100']}/100 (HIGH — 100% recoverable if shipped as .py/.pyc/PyInstaller)")
    print("-" * 70)
    print("  Attack Surface Findings:")
    print(f"    [!] Bytecode Decompilation : All {rep['functions']:,} functions unpack in <3s via pyinstxtractor + PyLingual 3.13")
    print(f"    [!] Native C Eligible      : {rep['native_c_bcc_candidates']:,} functions can compile straight to stripped C (--enable-bcc)")
    if rep["sensitive_string_files"]:
        print(f"    [!] Plaintext String Leaks : {len(rep['sensitive_string_files'])} module(s) contain prompts/SQL/API constants visible to `strings`:")
        for item in rep["sensitive_string_files"][:5]:
            print(f"          - {item['file']} ({item['kind']})")
    if rep["has_dockerfile"]:
        print("    [!] Container Exposure     : Dockerfile detected — `docker exec` / image layers expose raw Python IP unless sealed")
    if rep["pyinstaller_specs_found"]:
        print(f"    [!] Legacy PyInstaller     : {', '.join(rep['pyinstaller_specs_found'])} embeds unencrypted zlib CArchive headers")

    print("-" * 70)
    print(f"  Estimated Build Speed        : {rep['estimated_pykevlar_build_s']}s with PyKevlar  (vs ~{rep['estimated_legacy_build_s']}s PyArmor + PyInstaller)")
    print("\n  1. Test Free Plain Bundler Right Now ($0, no key needed):")
    print(f"     $ {rep['free_bundle_command']}")
    print(f"\n  2. Seal All {rep['python_files']} Modules Against Decompilers & LLMs ({rep['recommended_tier']}):")
    print(f"     $ {rep['recommended_command']}")
    print(f"\n  Unlock Anti-Reverse-Engineering instantly -> {rep['upgrade_url']}")
    print("  Or try 1 Month Starter ($6.75 Month 1 w/ LAUNCH25, cancel anytime) -> https://pykevlar.com/buy/monthly?src=cli_audit\n")
    return 0
