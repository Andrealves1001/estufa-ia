#!/usr/bin/env bash
# Um ciclo completo: lê sensores, foto (se for a hora), prepara os dados e chama o maestro.
# Rode pelo cron de hora em hora (veja scripts/crontab.exemplo).
set -uo pipefail
cd "$(dirname "$0")/.."

# Garante o uso da assinatura (Pro/Max) e não da API paga.
unset ANTHROPIC_API_KEY

LOG="dados/logs/ciclos.log"
mkdir -p dados/logs
echo "===== $(date '+%Y-%m-%d %H:%M') =====" >> "$LOG"

python3 tools/ler_sensores.py >> "$LOG" 2>&1
python3 tools/foto.py --se-preciso >> "$LOG" 2>&1
python3 tools/preparar_ciclo.py >> "$LOG" 2>&1

MODELO=$(python3 -c 'import json; print(json.load(open("config.json"))["modelo_maestro"])')

# Permissões: ler arquivos, chamar subagentes e rodar SOMENTE tools/acionar.py.
claude -p --model "$MODELO" \
  --allowedTools "Read,Agent,Task,Bash(python3 tools/acionar.py:*)" \
  < maestro/PROMPT.md >> "$LOG" 2>&1

echo >> "$LOG"
