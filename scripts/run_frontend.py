"""Convenience launcher for the Streamlit frontend."""

import subprocess
import sys


def main():
    """Launch the Streamlit frontend."""
    subprocess.run(
        [
            sys.executable,
            "-m",
            "streamlit",
            "run",
            "frontend/app.py",
            "--server.port",
            "8501",
            "--server.headless",
            "true",
        ]
    )


if __name__ == "__main__":
    main()