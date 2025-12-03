#!/usr/bin/env python3
import sys
from pathlib import Path

# Agregar src al path de Python
sys.path.insert(0, str(Path(__file__).parent / "src"))

from main import main

if __name__ == "__main__":
    main()
