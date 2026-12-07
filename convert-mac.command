#!/bin/bash
# Double-click this file, then drag the JSON file into the window.
if command -v python3 >/dev/null; then
    python3 "$(dirname "$0")/convert.py" "$@"
else
    echo "Python 3 is not installed. Download it from https://www.python.org/downloads/"
fi
read -r -p "Press Enter to close."
