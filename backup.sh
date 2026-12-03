#!/bin/bash
# madrasa-app SQLite DB backup — daily, keep last 14
SRC=/home/ubuntu/.nanobot/workspace/madrasa-app/data/madrasa.db
DEST=/home/ubuntu/.nanobot/workspace/madrasa-app/backups
mkdir -p "$DEST"
TS=$(date +%Y%m%d_%H%M%S)
if command -v sqlite3 >/dev/null 2>&1; then
  sqlite3 "$SRC" ".backup '$DEST/madrasa_$TS.db'"
else
  cp "$SRC" "$DEST/madrasa_$TS.db"
fi
# keep only last 14 backups
ls -1t "$DEST"/madrasa_*.db 2>/dev/null | tail -n +15 | xargs -r rm -f
echo "Backup done: $DEST/madrasa_$TS.db"
