"""
Genera un resumen semanal legible a partir de benchmark_trending_noisy.py
para revisar métricas de coherencia frente a la línea base de desviación estándar.
"""

from __future__ import annotations

import subprocess
import sys
from datetime import datetime
from pathlib import Path


def build_weekly_summary(project_dir: Path) -> str:
    benchmark_path = project_dir / "benchmark_trending_noisy.py"
    if not benchmark_path.exists():
        raise FileNotFoundError(f"No se encontró {benchmark_path}")

    proc = subprocess.run(
        [sys.executable, str(benchmark_path)],
        cwd=str(project_dir),
        capture_output=True,
        text=True,
        check=False,
    )

    lines = [line.strip() for line in proc.stdout.splitlines() if line.strip()]
    header = [
        f"Resumen semanal — {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        f"Estado del script: {'OK' if proc.returncode == 0 else f'Error ({proc.returncode})'}",
        "-" * 60,
    ]

    if lines:
        header.extend(lines)
    if proc.stderr.strip():
        header.append("--- STDERR ---")
        header.append(proc.stderr.strip())

    return "\n".join(header)


def main() -> None:
    project_dir = Path(__file__).resolve().parent
    summary = build_weekly_summary(project_dir)

    out_dir = project_dir / "weekly_summaries"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / f"summary_{datetime.now().strftime('%Y-%m-%d')}.txt"
    out_file.write_text(summary + "\n", encoding="utf-8")

    print(summary)
    print(f"\nGuardado en: {out_file}")


if __name__ == "__main__":
    main()
