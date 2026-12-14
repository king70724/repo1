"""Compatibility launcher; use `python src/main.py` for the game."""

import sys

script_path = __file__
separator_index = max(script_path.rfind("\\"), script_path.rfind("/"))
script_dir = script_path[:separator_index] if separator_index >= 0 else ""
src_path = f"{script_dir}{script_path[separator_index] if separator_index >= 0 else ''}src"
sys.path.insert(0, src_path)
from main import main

if __name__ == "__main__":
    main()
