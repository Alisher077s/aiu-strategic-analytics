#!/bin/bash
# AIU Strategic Analytics — macOS-та екі рет басып іске қосу
cd "$(dirname "$0")"
[ -d .venv ] || python3 -m venv .venv
source .venv/bin/activate
pip -q install -r requirements.txt
python run_all.py
open "http://localhost:8501" &
streamlit run app.py --server.port 8501
