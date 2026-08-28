"""
NetSage AI - Direct Python Runner
Allows running the entire Streamlit dashboard directly from your Python IDE
(e.g., clicking the 'Run' / 'Play' button in VS Code, PyCharm, Spyder, or IDLE)
without typing terminal commands.
"""

import os
import sys
import subprocess
from pathlib import Path


def main():
    base_dir = Path(__file__).resolve().parent
    app_path = base_dir / "app.py"

    print("=" * 65)
    print("        🌐 NETSAGE AI - DIRECT PYTHON LAUNCHER")
    print("=" * 65)
    print(f"Project Directory: {base_dir}")
    print(f"Target App:        {app_path}")
    print("=" * 65)
    print("\nStarting Streamlit web dashboard in your browser...\n")

    # Launch streamlit via subprocess using the current python executable
    cmd = [sys.executable, "-m", "streamlit", "run", str(app_path)]
    try:
        subprocess.run(cmd, check=True)
    except KeyboardInterrupt:
        print("\n[INFO] NetSage AI server stopped by user.")
    except Exception as e:
        print(f"\n[ERROR] Failed to start Streamlit: {e}")
        print("Tip: Make sure you ran 'pip install -r requirements.txt'")


if __name__ == "__main__":
    main()
