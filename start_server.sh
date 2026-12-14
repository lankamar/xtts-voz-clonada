#!/bin/bash
# Inicia LANKAMAR TTS v2 (Flask) en http://127.0.0.1:5001
cd "$(dirname "$0")"
source venv/bin/activate
python server/server.py
