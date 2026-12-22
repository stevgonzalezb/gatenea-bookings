"""Namecheap Passenger WSGI entry point.

Required at the repo root by Namecheap shared hosting. Adds src/
to sys.path then delegates to the container (main),
which configures every module and builds the WSGI application.
"""

import os
import sys

REPO_ROOT = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = os.path.join(REPO_ROOT, "src")
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from main import application  # noqa: E402

__all__ = ["application"]
