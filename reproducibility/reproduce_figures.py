"""Reproduce frozen CSV extractions and all 5 V2 vector figures for 24_J33."""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    subprocess.run([sys.executable, str(ROOT / "experiments" / "extract_frozen_data.py")], check=True)
    subprocess.run([sys.executable, str(ROOT / "figures_studio" / "_rebuild_v2_figures.py")], check=True)


if __name__ == "__main__":
    main()
