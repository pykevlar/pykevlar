# PyKevlar — Python Obfuscator, Anti-Decompiler & Single-Binary Compiler

<!-- mcp-name: io.github.pykevlar/pykevlar -->

**[Official Website](https://pykevlar.com/)** · **[GitHub & Action](https://github.com/pykevlar/pykevlar)** · **[Free Exposure Scanner](https://pykevlar.com/scanner)** · **[PyArmor Comparison & Benchmarks](https://pykevlar.com/pyarmor-alternative)** · **[Claude Code & MCP Server](https://pykevlar.com/agents)** · **[Production Docs](https://pykevlar.com/docs)**

**PyKevlar** (`pykevlar`) is a 15-core parallel Rust + Native C Python release compiler, hardware-locked licensing engine, and anti-reverse-engineering suite for **Python 3.10–3.14**.

Standard PyInstaller executables unpack in under five seconds using `pyinstxtractor` and neural decompilers like `PyLingual` or `pycdc`. PyKevlar replaces fragile two-step `PyArmor + PyInstaller` scripts with a **single native binary** that compiles **28.8× faster** (31.0s → **1.08s** cold build on 802 modules) with **zero runtime Python dependencies**.

---

## Install

```bash
pip install pykevlar
# or via uv:
uv tool install pykevlar
```

Audit any Python repository for decompiler & prompt-leak exposure in 50ms, or connect directly to **Claude Code / Cursor / Codex** via the built-in MCP server:

```bash
# Scan your codebase for pyinstxtractor / PyLingual / `strings` exposure:
pykevlar audit .

# Register the official PyKevlar MCP server in Claude Code:
claude mcp add pykevlar -- pykevlar-mcp
```

---

## How PyKevlar Stops Modern Python Reverse Engineering

| Reverse-Engineering Tool / Attack Vector | Plain PyInstaller | PyKevlar (Pro & Team) |
|---|---|---|
| **`pyinstxtractor` / `binwalk` archive extraction** | Extracts all `.pyc` files in ~2s | **Blocked** — `SPZ2` stream-encrypted container eliminates `MEI` & `zlib` magic headers |
| **`PyLingual` / `pycdc` / `uncompyle6` bytecode decompilers** | Recovers ~99% readable `.py` source | **Blocked** — per-function ChaCha20-Poly1305 Vectorcall Vaults; zero plaintext bytecode at rest |
| **`GhidraMCP` / `REA` / `IDA` autonomous LLM agents** | Summarizes symbols & C control flow | **Defeated** — `--anti-llm` CREAM AST identifier stripping, 64-bit MBA predicates & crypto honey-keys |
| **`Frida` / `sys.settrace` / Python 3.12+ PEP 669 `sys.monitoring`** | Dumps decrypted frames at runtime | **Blocked** — C-level vectorcall dispatch & active PEP 669 / debugger / `LD_PRELOAD` traps |
| **Unlicensed server copying & expired on-prem trials** | Unlimited copy-paste execution | **Enforced** — 198-byte ChaCha20-Poly1305 `pyarmor.rkey` bound to hardware UUID & UTC expiry |

---

## Quickstart Commands

### 1. Instant 1-File Evaluation OR Free 48-Hour Full-Repo Pro Key (`$0` — No Card Required)
Test ChaCha20 + `SPZ2` vault protection on a single file (`<= 6 KB`, 24h evaluation binary) immediately, or request a **Free 48-Hour Full Pro Key** to compile your entire repository:

```bash
# Quick 1-file evaluation build (verify pyinstxtractor fails in 5 seconds):
pykevlar build hello.py -F -O dist

# Or email yourself an instant 48-Hour Full Pro Key (PKA1-...) for multi-file repos:
pykevlar trial you@company.com
```

### 2. Full Anti-Reverse-Engineering + Native C Compilation (`Founding Pro Lifetime — $19 Once` · `Team+CI Lifetime — $49 Once`)
Activate your permanent offline Ed25519 license key once (works 100% offline on flights, air-gapped networks & CI via Ed25519 signatures):

```bash
pykevlar register "PKA1-..."

# Seal Python modules inside ChaCha20 vaults + transpile hot functions to stripped C + Anti-LLM stealth:
pykevlar build main.py \
  --protect apps \
  --enable-bcc \
  --anti-llm \
  --outer \
  -F -O dist

# Mint a per-customer hardware-bound, 365-day runtime key in 6ms (zero binary rebuilds):
pykevlar key -O dist -b spa-dev-a7256ca34bcac081 -e +365d
```

### 3. Zero-Docker macOS → Linux Cross-Compilation (`Team+CI Lifetime — $49 Once`)
Compile production `linux-x86_64` or `linux-arm64` ELF64 single binaries directly from an Apple Silicon MacBook:

```bash
pykevlar build main.py --target linux-x86_64 --enable-bcc --anti-llm -F -O dist-linux
```

---

## Plans & Founding Engineer Lifetime Deals (No Subscription!)

- **Free Eval (`$0`)**: 1-file `<= 6 KB` evaluation armor (24h expiry), **Free 48-Hour Full Pro Key** (`pykevlar trial you@company.com`), plain bundler (`--no-armor`), `audit`, and `pykevlar-mcp`.
- **[Founding Pro Lifetime — `$19` One-Time](https://pykevlar.com/buy/lifetime?src=pypi_readme)** *(First 25 Founding Engineers — reg. `$39/yr`, vs. `$89` PyArmor Pro)*: **Pay once, own forever (zero recurring subscription!)** · **3 developer workstations**, permanent offline Ed25519 key, ChaCha20 vaults, `--enable-bcc` C transpiler, `--anti-llm`, and customer `--outer` hardware/expiry `rkey` licensing.
- **[Founding Team + CI/CD Lifetime — `$49` One-Time](https://pykevlar.com/buy/team-lifetime?src=pypi_readme)** *(reg. `$79/yr`, vs. `$158` PyArmor Group)*: **Pay once, own forever** · Everything in Pro + **25 workstations**, **unlimited GitHub Actions / GitLab / Docker CI runners** (`PYKEVLAR_LICENSE` + `uses: pykevlar/pykevlar@v2`), zero-Docker macOS → Linux cross-compilation, and 15-core Next.js chunk obfuscation (`pykevlar frontend`).

Try the live browser encrypt-and-disassemble sandbox at **[https://pykevlar.com](https://pykevlar.com/)**.
