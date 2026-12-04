#!/usr/bin/env bash
# Verifica se a API e o Ollama estão de pé.
# Uso: scripts/health-check.sh
set -euo pipefail

API_URL="${API_URL:-http://localhost:8000}"

echo "==> Verificando API (${API_URL}/health)"
response="$(curl -fsS "${API_URL}/health")"
echo "${response}"
echo

if echo "${response}" | grep -q '"status":[[:space:]]*"ok"'; then
  echo "API saudável e Ollama acessível."
else
  echo "API no ar, mas Ollama indisponível ou degradado."
  exit 1
fi
