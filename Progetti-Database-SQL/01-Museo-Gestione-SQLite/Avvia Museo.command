#!/bin/bash
# Apri con doppio clic per avviare MuseoDB dal Mac.
cd "$(dirname "$0")" || exit 1
if ! command -v python3 >/dev/null 2>&1; then
  echo "Python 3 non trovato. Installa Python 3, poi riprova."
  read -r -p "Premi Invio per chiudere..."
  exit 1
fi
python3 server.py
read -r -p "Premi Invio per chiudere..."
