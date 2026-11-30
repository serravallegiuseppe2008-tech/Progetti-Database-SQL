#!/bin/bash
set -u
CONTENTS="$(cd "$(dirname "$0")/.." && pwd)"
SOURCE="$CONTENTS/Resources/NutriFlow"
DATA="$HOME/Library/Application Support/NutriFlow"
LOG_DIR="$HOME/Library/Logs"
LOG_FILE="$LOG_DIR/NutriFlow.log"

export PATH="/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin:${PATH:-}"
PYTHON=""
for candidate in /opt/homebrew/bin/python3 /usr/local/bin/python3 /usr/bin/python3; do
  if [ -x "$candidate" ]; then PYTHON="$candidate"; break; fi
done
if [ -z "$PYTHON" ]; then PYTHON="$(command -v python3 2>/dev/null || true)"; fi
if [ -z "$PYTHON" ]; then
  /usr/bin/osascript -e 'display dialog "NutriFlow richiede Python 3. Sul tuo Mac non è stato trovato." with title "NutriFlow" buttons {"OK"} default button "OK" with icon caution'
  exit 1
fi

/bin/mkdir -p "$DATA" "$LOG_DIR"
# Aggiorna il programma mantenendo intatto il database personale.
/bin/cp "$SOURCE/server.py" "$DATA/server.py"
/bin/cp "$SOURCE/avvia.py" "$DATA/avvia.py"
/bin/rm -rf "$DATA/static" "$DATA/templates"
/bin/cp -R "$SOURCE/static" "$DATA/static"
/bin/cp -R "$SOURCE/templates" "$DATA/templates"
if [ ! -f "$DATA/nutriflow.db" ]; then
  /bin/cp "$SOURCE/nutriflow.db" "$DATA/nutriflow.db"
fi

cd "$DATA" || exit 1
/usr/bin/nohup "$PYTHON" "$DATA/avvia.py" >>"$LOG_FILE" 2>&1 &
exit 0
