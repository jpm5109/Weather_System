"""Pytest configuration: ensure project root is on sys.path for imports.

This makes tests import packages from the repo root reliably whether pytest
is invoked from IDEs, CI, or the command line.
"""
import sys
from pathlib import Path

# Insert project root (one level above tests/) into sys.path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))
