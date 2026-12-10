#!/usr/bin/env python
"""Start the localhost HTTP API used by the mistake-notebook backend.

Usage:
    python scripts/start_http.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.http_api.server import main


if __name__ == "__main__":
    main()
