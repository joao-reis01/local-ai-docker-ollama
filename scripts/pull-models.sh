#!/usr/bin/env bash
# Baixa um ou mais modelos dentro do container do Ollama.
# Uso: scripts/pull-models.sh [modelo ...]
# Sem argumentos, baixa o modelo padrão (gemma:2b).
set -euo pipefail

if [ "$#" -eq 0 ]; then
  MODELS=("gemma:2b")
else
  MODELS=("$@")
fi

for model in "${MODELS[@]}"; do
  echo "==> Baixando modelo: ${model}"
  docker compose exec -T ollama ollama pull "${model}"
done

echo
echo "==> Modelos instalados:"
docker compose exec -T ollama ollama list
