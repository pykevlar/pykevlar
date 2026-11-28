#!/usr/bin/env python3
"""
Reproducible PyKevlar Build-Speed & Exposure Audit Benchmark.
Usage:
    pip install -U pykevlar
    python3 benchmarks/reproduce_bench.py
"""
from __future__ import annotations
import shutil
import subprocess
import tempfile
import time
from pathlib import Path


def generate_synthetic_project(root: Path, num_modules: int = 50) -> Path:
    pkg = root / "sample_app"
    pkg.mkdir(parents=True, exist_ok=True)
    (pkg / "__init__.py").write_text("__version__ = '1.0.0'\n", encoding="utf-8")
    for idx in range(num_modules):
        (pkg / f"mod_{idx:03d}.py").write_text(
            f"SYSTEM_PROMPT_{idx} = 'Proprietary agent workflow instructions #{idx}'\n"
            f"def compute_alpha_{idx}(x: float) -> float:\n"
            f"    return (x * 1.{idx + 1}73) + {idx}\n",
            encoding="utf-8",
        )
    imports = "\n".join(f"from sample_app.mod_{i:03d} import compute_alpha_{i}" for i in range(num_modules))
    calls = " + ".join(f"compute_alpha_{i}(1.5)" for i in range(num_modules))
    entry = root / "main.py"
    entry.write_text(f"{imports}\n\nif __name__ == '__main__':\n    print(round({calls}, 2))\n", encoding="utf-8")
    return entry


def main() -> None:
    if not shutil.which("pykevlar"):
        raise SystemExit("Install pykevlar first: pip install -U pykevlar")

    with tempfile.TemporaryDirectory(prefix="pykevlar_bench_") as tmp:
        root = Path(tmp)
        entry = generate_synthetic_project(root, num_modules=50)

        print("1) Running `pykevlar audit`...")
        t0 = time.perf_counter()
        subprocess.run(["pykevlar", "audit", str(root)], check=False)
        print(f"   Audit wall time: {(time.perf_counter() - t0) * 1000:.1f} ms\n")

        print("2) Running `pykevlar build --no-armor -F` (Basic Free Rust Bundler)...")
        t1 = time.perf_counter()
        subprocess.run(["pykevlar", "build", str(entry), "--no-armor", "-F", "-O", str(root / "dist_pk")], check=True)
        pk_elapsed = time.perf_counter() - t1
        print(f"   PyKevlar single-binary build time: {pk_elapsed:.2f}s\n")

        if shutil.which("pyinstaller"):
            print("3) Running `pyinstaller --onefile` for direct local comparison...")
            t2 = time.perf_counter()
            subprocess.run(
                ["pyinstaller", "--onefile", "--distpath", str(root / "dist_pyi"), "--workpath", str(root / "build_pyi"), "--specpath", str(root), str(entry)],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=True,
            )
            pyi_elapsed = time.perf_counter() - t2
            print(f"   PyInstaller single-binary build time: {pyi_elapsed:.2f}s ({pyi_elapsed / max(pk_elapsed, 0.01):.1f}x slower than PyKevlar)")
        else:
            print("3) (Optional) `pip install pyinstaller` to compare local PyInstaller --onefile timing.")


if __name__ == "__main__":
    main()
