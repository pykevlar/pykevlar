"""
PyKevlar Official Model Context Protocol (MCP) Server (`pykevlar-mcp`).
Zero-dependency JSON-RPC 2.0 stdio server for Claude Code, Cursor, Windsurf, Codex & Antigravity.

Quick setup:
  claude mcp add pykevlar -- pykevlar-mcp
  # or via uvx:
  claude mcp add pykevlar -- uvx --from pykevlar pykevlar-mcp
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from . import __version__
from ._cli import get_binary_path
from .auditor import scan_repository

TOOLS = [
    {
        "name": "audit_python_exposure",
        "description": (
            "Scan a Python/Django/FastAPI/AI repository for reverse-engineering exposure "
            "(pyinstxtractor, PyLingual bytecode recovery, plaintext prompt/SQL/secret strings, "
            "Docker source leaks) and generate the exact `pykevlar build` command."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_dir": {
                    "type": "string",
                    "description": "Path to the Python repository or entry script to audit (defaults to current directory).",
                }
            },
        },
    },
    {
        "name": "check_pykevlar_license",
        "description": "Check installed PyKevlar CLI version, active subscription tier (Basic Free vs Pro $39/yr vs Team $79/yr), and hardware token.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "bundle_python_free",
        "description": (
            "Compile a Python entry script into a fast standalone native executable using PyKevlar Basic (Free --no-armor mode, "
            "28.8x faster PyInstaller replacement). Note: code obfuscation & anti-reverse-engineering require Pro/Team."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "entry_script": {"type": "string", "description": "Path to main Python script (e.g. main.py)"},
                "output_dir": {"type": "string", "description": "Output directory (default: dist)"},
                "onefile": {"type": "boolean", "description": "Emit single-file executable (-F)", "default": True},
            },
            "required": ["entry_script"],
        },
    },
    {
        "name": "build_protected_release",
        "description": (
            "Build an obfuscated, anti-decompiler, Anti-LLM hardened commercial Python binary using PyKevlar Pro/Team "
            "(ChaCha20 function vaults, SPZ2 encrypted archive, --enable-bcc native C transpilation, --outer rkey support)."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "entry_script": {"type": "string", "description": "Path to main Python script"},
                "protect_packages": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "First-party package/module names to armor (e.g. ['app', 'core'])",
                },
                "output_dir": {"type": "string", "description": "Output directory (default: dist)"},
                "enable_bcc": {"type": "boolean", "default": True},
                "anti_llm": {"type": "boolean", "default": True},
                "outer_rkey": {"type": "boolean", "default": False},
                "target_linux": {
                    "type": "string",
                    "description": "Optional cross-compile target (Team tier): 'linux-x86_64' or 'linux-arm64'",
                },
            },
            "required": ["entry_script"],
        },
    },
]


def _call_cli(cli_args: list[str], cwd: str | None = None) -> dict:
    bin_p = get_binary_path()
    proc = subprocess.run([str(bin_p), *cli_args], cwd=cwd, text=True, capture_output=True, timeout=180)
    return {
        "exit_code": proc.returncode,
        "stdout": proc.stdout[-8000:],
        "stderr": proc.stderr[-8000:],
    }


def _handle_tool_call(name: str, arguments: dict) -> tuple[bool, str]:
    if name == "audit_python_exposure":
        p = Path(arguments.get("project_dir") or ".").expanduser()
        if not p.exists():
            return True, f"Directory not found: {p}"
        rep = scan_repository(p)
        return False, json.dumps(rep, indent=2)

    if name == "check_pykevlar_license":
        lic = _call_cli(["license"])
        hd = _call_cli(["hdinfo"])
        return False, json.dumps(
            {
                "pykevlar_version": __version__,
                "license_status": lic["stdout"].strip() or lic["stderr"].strip(),
                "hardware_info": hd["stdout"].strip(),
                "pricing_and_portal": "https://pykevlar.com/#pricing | https://pykevlar.com/portal",
            },
            indent=2,
        )

    if name == "bundle_python_free":
        entry = str(arguments["entry_script"])
        out_dir = str(arguments.get("output_dir") or "dist")
        cmd = ["build", entry, "--no-armor", "-O", out_dir]
        if arguments.get("onefile", True):
            cmd.append("-F")
        res = _call_cli(cmd)
        return res["exit_code"] != 0, json.dumps(res, indent=2)

    if name == "build_protected_release":
        entry = str(arguments["entry_script"])
        out_dir = str(arguments.get("output_dir") or "dist")
        cmd = ["build", entry, "--mix-str", "-F", "-O", out_dir]
        for pkg in arguments.get("protect_packages") or []:
            cmd.extend(["--protect", str(pkg)])
        if arguments.get("enable_bcc", True):
            cmd.append("--enable-bcc")
        if arguments.get("anti_llm", True):
            cmd.append("--anti-llm")
        if arguments.get("outer_rkey", False):
            cmd.append("--outer")
        if arguments.get("target_linux"):
            cmd.extend(["--target", str(arguments["target_linux"])])
        res = _call_cli(cmd)
        if res["exit_code"] != 0 and ("subscription" in res["stderr"].lower() or "license" in res["stderr"].lower()):
            res["upgrade_instructions"] = (
                "Anti-reverse-engineering requires an active PyKevlar Pro ($29.25/yr w/ LAUNCH25) or Team ($59.25/yr w/ LAUNCH25) license. "
                "1-click Stripe Checkout: https://pykevlar.com/buy/pro?src=mcp (or https://pykevlar.com/buy/team?src=mcp for CI/Docker), "
                "then run `pykevlar register <PKA1_CODE>`."
            )
        return res["exit_code"] != 0, json.dumps(res, indent=2)

    return True, f"Unknown tool: {name}"


def _reply(req_id, result: dict) -> None:
    msg = {"jsonrpc": "2.0", "id": req_id, "result": result}
    sys.stdout.write(json.dumps(msg) + "\n")
    sys.stdout.flush()


def main() -> int:
    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except Exception:
            continue

        method = req.get("method", "")
        req_id = req.get("id")
        params = req.get("params") or {}

        if method == "initialize":
            _reply(
                req_id,
                {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "pykevlar-mcp", "version": __version__},
                },
            )
        elif method == "notifications/initialized":
            continue
        elif method == "ping":
            _reply(req_id, {})
        elif method == "tools/list":
            _reply(req_id, {"tools": TOOLS})
        elif method == "tools/call":
            is_err, text = _handle_tool_call(str(params.get("name") or ""), params.get("arguments") or {})
            _reply(req_id, {"content": [{"type": "text", "text": text}], "isError": is_err})
        elif req_id is not None:
            msg = {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}
            sys.stdout.write(json.dumps(msg) + "\n")
            sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
