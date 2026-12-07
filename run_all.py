#!/usr/bin/env python3
"""Repository-root shim:  python run_all.py  ==  python code/run_all.py."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "code"))
from run_all import main

if __name__ == "__main__":
    sys.exit(main())
