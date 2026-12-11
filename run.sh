#!/usr/bin/env sh

if [[ ! -f "./pyvenv.cfg" ]] then
   python3 -m venv --system-site-packages .
fi

source bin/activate
pip install -r requirements.txt
python3 ./src/main.py
