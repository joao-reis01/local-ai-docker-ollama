#!/usr/bin/env bash
# Benchmark simples de inferência local: mede latência ponta-a-ponta e
# tokens/segundo reportados pelo Ollama através da API.
# Uso: scripts/benchmark.sh [modelo] [prompt]
set -euo pipefail

API_URL="${API_URL:-http://localhost:8000}"
MODEL="${1:-gemma:2b}"
PROMPT="${2:-Explique em uma frase o que é um container Docker.}"
RUNS="${RUNS:-3}"

echo "==> Benchmark de inferência local"
echo "Modelo: ${MODEL}"
echo "Execuções: ${RUNS}"
echo

for i in $(seq 1 "${RUNS}"); do
  start=$(date +%s%N)
  result=$(curl -fsS -X POST "${API_URL}/api/generate" \
    -H "Content-Type: application/json" \
    -d "{\"model\": \"${MODEL}\", \"prompt\": \"${PROMPT}\"}")
  end=$(date +%s%N)

  tps=$(echo "${result}" | grep -o '"tokens_per_second":[0-9.]*' | cut -d: -f2)
  wall_ms=$(( (end - start) / 1000000 ))

  echo "Execução ${i}: tempo_total=${wall_ms}ms tokens_por_segundo=${tps:-N/A}"
done
