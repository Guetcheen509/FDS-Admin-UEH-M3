"""Calcule le score CRAP de chaque fonction de app/ (consignes du cours).

    CRAP(f) = complexité(f)² × (1 − couverture(f)/100)³ + complexité(f)

La complexité cyclomatique vient de radon ; la couverture par fonction vient
de coverage.py (lignes exécutées parmi les lignes exécutables de la fonction).

Utilisation, depuis backend/ :
    coverage run -m pytest
    coverage json -o coverage.json
    python tools/crap_report.py            # échoue si une fonction atteint 30
    python tools/crap_report.py --all      # liste toutes les fonctions
"""

import argparse
import json
import sys
from pathlib import Path

from radon.complexity import cc_visit

THRESHOLD = 30
BACKEND = Path(__file__).resolve().parents[1]


def crap(complexity: int, coverage_percent: float) -> float:
    uncovered = 1 - coverage_percent / 100
    return complexity**2 * uncovered**3 + complexity


def function_coverage(start: int, end: int, executed: set[int], missing: set[int]) -> float:
    lines = [n for n in range(start, end + 1) if n in executed or n in missing]
    if not lines:
        return 100.0
    return 100.0 * sum(1 for n in lines if n in executed) / len(lines)


def collect(coverage_file: Path) -> list[tuple[float, int, float, str]]:
    data = json.loads(coverage_file.read_text(encoding="utf-8"))["files"]
    rows = []
    for path in sorted((BACKEND / "app").rglob("*.py")):
        key = next((k for k in data if Path(k).resolve() == path.resolve()), None)
        executed = set(data[key]["executed_lines"]) if key else set()
        missing = set(data[key]["missing_lines"]) if key else set()
        for block in cc_visit(path.read_text(encoding="utf-8")):
            if not hasattr(block, "lineno"):
                continue
            percent = function_coverage(block.lineno, block.endline, executed, missing) if key else 0.0
            name = f"{path.relative_to(BACKEND).as_posix()}:{block.lineno} {block.fullname}"
            rows.append((crap(block.complexity, percent), block.complexity, percent, name))
    return sorted(rows, reverse=True)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--coverage", default=str(BACKEND / "coverage.json"))
    parser.add_argument("--all", action="store_true")
    args = parser.parse_args()

    rows = collect(Path(args.coverage))
    shown = rows if args.all else [r for r in rows if r[0] >= THRESHOLD]
    print(f"{'CRAP':>7} {'CC':>4} {'COUV.':>7}  FONCTION")
    for score, complexity, percent, name in shown:
        print(f"{score:7.1f} {complexity:4d} {percent:6.1f}%  {name}")
    worst = rows[0][0] if rows else 0.0
    print(f"\n{len(rows)} fonctions, CRAP maximal {worst:.1f} (seuil {THRESHOLD}).")
    return 1 if worst >= THRESHOLD else 0


if __name__ == "__main__":
    sys.exit(main())
