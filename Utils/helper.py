"""
Helper utilities for relative path addressing and resource management.
"""

import os


ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG_DIR = os.path.join(ROOT_DIR, "logs")


if __name__ == "__main__":
    print(ROOT_DIR)
