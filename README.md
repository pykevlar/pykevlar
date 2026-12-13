# PyKevlar — Python 3.10–3.14 Obfuscator, Anti-Decompiler & Single-Binary Compiler

<!-- mcp-name: io.github.pykevlar/pykevlar -->

[![PyPI version](https://img.shields.io/pypi/v/pykevlar?color=4F46E5&label=PyPI)](https://pypi.org/project/pykevlar/)
[![PyPI Downloads](https://img.shields.io/pypi/dm/pykevlar?color=10B981&label=Downloads)](https://pypi.org/project/pykevlar/)
[![Python 3.10-3.14](https://img.shields.io/badge/Python-3.10%20--%203.14-blue.svg)](https://pykevlar.com/docs)
[![Platforms](https://img.shields.io/badge/Platforms-Windows_.exe_%7C_macOS_%7C_Linux-10B981.svg)](https://pypi.org/project/pykevlar/)
[![Download Proof Binary](https://img.shields.io/badge/Inspect_Compiled_Binary-0_Leaks-111827.svg)](https://pykevlar.com/proof)
[![vs. PyArmor 9](https://img.shields.io/badge/vs._PyArmor_9-28.8x_Faster-4F46E5.svg)](https://pykevlar.com/pyarmor-alternative)

**[Official Website](https://pykevlar.com/)** · **[Download Proof Binary](https://pykevlar.com/proof)** · **[Live 4ms Sandbox](https://pykevlar.com/#playground)** · **[vs. PyArmor 9](https://pykevlar.com/pyarmor-alternative)** · **[Claude Code & MCP](https://pykevlar.com/agents)** · **[Docs](https://pykevlar.com/docs)**

**PyKevlar** (`pykevlar`) is a 15-core parallel **Rust + Native C** Python release compiler, hardware-locked licensing engine, and anti-reverse-engineering suite for **Python 3.10–3.14** on **Windows (`.exe`), macOS, and Linux**.

Since PyInstaller 6 removed `--key`, standard executables unpack in under 5 seconds using `pyinstxtractor` + `PyLingual`. PyKevlar replaces fragile two-step `PyArmor + PyInstaller` scripts with a **single native binary** that compiles **28.8× faster** (`31.0s` → **`1.08s`** cold build on 802 modules) with **zero runtime Python dependencies** and **100% offline Ed25519 licensing**.

---

## See the Difference in 5 Seconds

```text
# Plain PyInstaller 6 binary (unpacked in 3 seconds):
$ python pyinstxtractor.py dist/app
[+] Found PyInstaller archive (Python 3.13) -> extracted 418 .pyc files
# PyLingual / pycdc recovers ~99% readable .py source, SQL queries & prompts

# PyKevlar sealed binary (1.08s build):
$ pykevlar build app.py --protect core --enable-bcc --anti-llm -F -O dist
$ python pyinstxtractor.py dist/app
[!] Error: Unsupported pyinstaller version or not a pyinstaller archive (SPZ2 stream cipher)
$ strings dist/app | grep -i "secret_formula"
(0 matches — ChaCha20-Poly1305 per-function Vectorcall Vaults + co_consts == (None,))
```

> **Verify before installing:**
> - **Inspect a real compiled binary (`Linux x86_64` & `macOS arm64`)**: Download from **[pykevlar.com/proof](https://pykevlar.com/proof)** alongside the exact source file and run `./verify.sh` (`0` leaked secrets, `0` PyInstaller `MEI` headers).
> - **Test in your browser (4ms, zero install)**: Paste any Python function into **[pykevlar.com/#playground](https://pykevlar.com/#playground)** to compare raw `.pyc` bytecode vs. PyKevlar's ChaCha20 vault stub live.

---

## Install & Instant Evaluation (`$0` — No Card Required)

```bash
pip install -U pykevlar
# or via uv:
uv tool install pykevlar
```

1. **50ms Local Security Audit** (scans for `pyinstxtractor`, `PyLingual`, and prompt-leak exposure):
   ```bash
   pykevlar audit .
   ```
2. **Instant 1-File ChaCha20 Evaluation OR Free 48-Hour Full-Repo Pro Key** (`$0`, no credit card):
   ```bash
   # Test ChaCha20 + SPZ2 single-file armor immediately (<= 6 KB, 24h eval binary):
   pykevlar build hello.py -F -O dist

   # Or generate & auto-activate an instant Free 48-Hour Full Pro Key for your entire repo (v2.3.1+):
   pykevlar trial you@company.com
   ```
3. **Connect Official MCP Server to Claude Code / Cursor / Codex**:
   ```bash
   claude mcp add pykevlar -- pykevlar-mcp
   ```


---

## Built-in MCP Server (`src/pykevlar/mcp_server.py`)

This repository implements a zero-dependency **Model Context Protocol (MCP)** stdio JSON-RPC 2.0 server in [`src/pykevlar/mcp_server.py`](src/pykevlar/mcp_server.py) backed by our local AST/bytecode exposure auditor in [`src/pykevlar/auditor.py`](src/pykevlar/auditor.py).

### Exposed MCP Tools
- **`audit_python_exposure`**: Scans any local Python directory or `.py` file (`<= 50ms`) for plaintext `pyinstxtractor`/`PyLingual` exposure, hardcoded system prompts, API credentials, and proprietary numeric formulas, returning a structured risk score (`0–100`) and remediation flags.
- **`build_armored_binary`**: Wraps `pykevlar build` to compile sealed single-file executables (`-F`) or directories (`-D`) across Windows (`.exe`), macOS, and Linux (`--enable-bcc`, `--anti-llm`, `--outer`).
- **`verify_binary_protection`**: Runs `pykevlar verify` against compiled output to confirm zero leaked `.py` source files or exposed `MEI` archive headers.
- **`check_license_status`**: Inspects active offline Ed25519 license tier, workstation status, and hardware fingerprint (`hdinfo`).

### Run Directly From Source or Docker
```bash
# Via Claude Code / Cursor / Codex:
claude mcp add pykevlar -- pykevlar-mcp
# Or run the stdio MCP server directly from this repo:
PYTHONPATH=src python -m pykevlar.mcp_server
# Or build & run the included Dockerfile:
docker build -t pykevlar-mcp . && docker run -i --rm pykevlar-mcp
```

---

## How PyKevlar Stops Modern Python Reverse Engineering

| Reverse-Engineering Tool / Attack Vector | Plain PyInstaller 6 | PyKevlar (Pro & Team) |
|---|---|---|
| **`pyinstxtractor` / `binwalk` archive extraction** | Extracts all `.pyc` files in ~2s | **Blocked** — `SPZ2` stream-encrypted container eliminates `MEI` & `zlib` magic headers |
| **`PyLingual` / `pycdc` / `uncompyle6` decompilers** | Recovers ~99% readable `.py` source | **Blocked** — per-function ChaCha20-Poly1305 Vectorcall Vaults; zero plaintext bytecode at rest |
| **`GhidraMCP` / `REA` / `IDA` autonomous LLM agents** | Summarizes symbols & C control flow | **Defeated** — `--anti-llm` CREAM AST identifier stripping, 64-bit MBA predicates & crypto honey-keys |
| **`Frida` / `sys.settrace` / PEP 669 `sys.monitoring`** | Dumps decrypted frames at runtime | **Blocked** — C-level vectorcall dispatch & active PEP 669 / debugger / `LD_PRELOAD` traps |
| **Unlicensed server copying & expired trials** | Unlimited copy-paste execution | **Enforced** — 198-byte ChaCha20-Poly1305 `pyarmor.rkey` bound to hardware UUID & UTC expiry |

---

## Production Quickstart & PyArmor 9 Drop-In Migration

PyKevlar preserves familiar PyArmor flags (`--enable-bcc`, `--enable-rft`, `--mix-str`, `--outer`, `key -e +365d -b <hwid>`, `hdinfo`) while collapsing PyInstaller directly into `pykevlar build`:

```bash
# 1. Activate your permanent offline Ed25519 key (works 100% air-gapped):
pykevlar register "PKA1-..."

# 2. Seal Python modules inside ChaCha20 vaults + compile hot paths to stripped C + Anti-LLM stealth:
pykevlar build main.py   --protect apps   --enable-bcc   --anti-llm   --outer   -F -O dist

# 3. Mint a per-customer hardware-bound, expiring runtime key in 6ms (zero binary rebuilds):
pykevlar key -O dist -b spa-dev-a7256ca34bcac081 -e +365d

# 4. Assert zero leaked .py files inside the compiled executable:
pykevlar verify dist/main --protect apps
```

### Zero-Docker macOS → Linux Cross-Compilation & GitHub Actions CI (`Team+CI Lifetime`)

```bash
# Build production glibc 2.28+ Linux ELF64 binaries directly on Apple Silicon macOS:
pykevlar build main.py --target linux-x86_64 --enable-bcc --anti-llm -F -O dist-linux
```

```yaml
# .github/workflows/release.yml — zero daemons, zero /dev/disk hacks, zero rate limits:
- name: Build Sealed Single-File Binary
  uses: pykevlar/pykevlar@v2
  env:
    PYKEVLAR_LICENSE: ${{ secrets.PYKEVLAR_LICENSE }}
  with:
    entry: src/main.py
    protect: src
    args: --enable-bcc --anti-llm --outer -F -O dist
```

---

## Founding Batch #1 — One-Time Lifetime Passes (No Subscription!)

First 25 Founding Engineers (**`24 / 25` spots remaining** — Batch #2 moves to `$49` / `$99`). Pay once, own forever, backed by a **14-day compatibility refund guarantee**:

| Plan | Price | Seats & Capabilities |
|---|---|---|
| **Free Eval & Audit** | **`$0`** | `pykevlar audit .`, `pykevlar-mcp`, `--no-armor` bundler, 1-file `<= 6 KB` armor eval, **Free 48-Hour Full Pro Key** (`pykevlar trial <email>`) |
| **[Founding Pro Lifetime](https://pykevlar.com/buy/lifetime?src=github_readme)** | **`$19` Once** *(vs. `$89` PyArmor Pro)* | **Pay once, never renews** · 3 developer workstations, permanent offline Ed25519 key, ChaCha20 vaults, `--enable-bcc`, `--anti-llm`, unlimited customer `--outer` hardware/expiry `pyarmor.rkey` files |
| **[Founding Team + CI/CD Lifetime](https://pykevlar.com/buy/team-lifetime?src=github_readme)** | **`$49` Once** *(vs. `$158` PyArmor Group)* | **Pay once, never renews** · Everything in Pro + **25 workstations**, **unlimited GitHub Actions / GitLab / Docker CI runners** (`PYKEVLAR_LICENSE`), zero-Docker macOS → Linux cross-builds, 15-core Next.js chunk obfuscator |

**[Compare PyKevlar vs. PyArmor 9 & Nuitka →](https://pykevlar.com/pyarmor-alternative)** · **[Try Live 4ms Browser Sandbox →](https://pykevlar.com/#playground)**
