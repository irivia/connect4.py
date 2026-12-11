if (-not (Test-Path "pyvenv.cfg" -PathType Leaf)) {
   python3 -m venv --system-site-packages .
}

.\Scripts\activate
pip install -r requirements.txt
python3 ./src/main.py
