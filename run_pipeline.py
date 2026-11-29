import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

scripts = [
    "01_extract_travellers_v6.py",
    "02_quality_check.py",
    "03_clean_data.py",
    "04_presence.py",
    "05_heatmap.py",
]

for script in scripts:
    print(f"\n--- Running {script} ---", flush=True)

    subprocess.run(
        [sys.executable, str(BASE_DIR / "scripts" / script)],
        cwd=BASE_DIR,
        check=True
    )

print("\nPipeline completed successfully.")