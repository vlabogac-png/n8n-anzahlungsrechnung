#!/bin/zsh
# Startet n8n lokal (http://localhost:5678). Vorher einmal: npm install
HIER="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$HIER/ausgang"

export N8N_USER_FOLDER="$HIER/.n8n"
export N8N_PORT=5678
export N8N_DIAGNOSTICS_ENABLED=false
export N8N_PERSONALIZATION_ENABLED=false
# Dateien lesen und schreiben nur im Ausgang-Ordner
export N8N_RESTRICT_FILE_ACCESS_TO="$HIER/ausgang"
# "Execute Command" ist ab n8n 2 aus, hier für die PDF-Erzeugung eingeschaltet
export NODES_EXCLUDE='[]'
export GENERIC_TIMEZONE="Europe/Berlin"

exec "$HIER/node_modules/.bin/n8n" "$@"
