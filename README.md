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

### 1. Free Standalone Bundler (`Basic — $0`)
Use PyKevlar as an ultra-fast single-binary replacement for `PyInstaller` (plain packaging without code obfuscation):

```bash
pykevlar build main.py --no-armor -F -O dist
```

### 2. Full Anti-Reverse-Engineering + Native C Compilation (`Pro — $39/yr` · `Team — $79/yr`)
Activate your multi-device subscription key once (works offline on flights & air-gapped networks via Ed25519 signatures):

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

### 3. Zero-Docker macOS → Linux Cross-Compilation (`Team — $79/yr`)
Compile production `linux-x86_64` or `linux-arm64` ELF64 single binaries directly from an Apple Silicon MacBook:

```bash
pykevlar build main.py --target linux-x86_64 --enable-bcc --anti-llm -F -O dist-linux
```

---

## Plans & Licensing

- **Basic ($0 Free)**: Unprotected standalone binary bundling (`--no-armor`), `audit`, `pykevlar-mcp`, `bench`, `hdinfo`, `cache`, `verify`. *(All anti-reverse-engineering & code obfuscation features require an active Pro or Team subscription.)*
- **Pro ($39/yr — $29.25/yr Year 1 w/ code `LAUNCH25`)**: Full 7-layer anti-reverse-engineering, ChaCha20 vaults, `--enable-bcc` C transpiler, `--anti-llm`, customer `--outer` hardware/expiry `rkey` licensing, and **3 developer build devices** (14-day compatibility money-back guarantee).
- **Team ($79/yr — $59.25/yr Year 1 w/ code `LAUNCH25`)**: Everything in Pro + **25 build devices**, unlimited CI/CD & Docker runners (`PYKEVLAR_LICENSE` + `uses: pykevlar/pykevlar@v2`), zero-Docker macOS → Linux cross-compilation, and 15-core Next.js chunk obfuscation (`pykevlar frontend`).

Learn more and get started at **[https://pykevlar.com](https://pykevlar.com/)**.
