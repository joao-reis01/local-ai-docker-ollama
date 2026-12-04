# Arquitetura

O projeto é composto por três serviços, cada um em seu próprio container,
orquestrados via Docker Compose:

```mermaid
flowchart LR
    U[Usuário / Browser] -->|HTTP :8080| WEB[web (Nginx)]
    WEB -->|proxy /api, /health| API[api (FastAPI)]
    API -->|REST :11434| OLLAMA[ollama (Ollama Engine)]
    OLLAMA --- VOL[(volume: ollama_data)]
```

## Serviços

| Serviço  | Imagem / build | Responsabilidade                                                                 |
|----------|-----------------|-----------------------------------------------------------------------------------|
| `ollama` | `ollama/ollama` | Executa os LLMs localmente (ex.: Gemma), expõe API REST própria na porta 11434.   |
| `api`    | `./api`         | Orquestra o Ollama: expõe `/api/generate`, `/api/chat`, `/api/models`, métricas.  |
| `web`    | `./web`         | Interface de chat estática, servida por Nginx, que faz proxy reverso para a API. |

## Fluxo de uma requisição de chat

1. O navegador envia `POST /api/chat` para o Nginx (`web`).
2. O Nginx faz proxy para `api:8000/api/chat`.
3. A API monta o payload no formato esperado pelo Ollama e chama
   `ollama:11434/api/chat`.
4. O Ollama executa a inferência localmente e retorna a resposta, incluindo
   contadores de avaliação (`eval_count`, `eval_duration`).
5. A API calcula `tokens_per_second` a partir desses contadores e devolve a
   resposta já enriquecida para o front-end.

## Observabilidade e consumo de recursos

- `GET /api/metrics` expõe uso de CPU e memória do host onde a API roda
  (via `psutil`), atualizado periodicamente pela interface web.
- Cada resposta de `/api/generate` e `/api/chat` traz `eval_count`,
  `eval_duration_ms` e `tokens_per_second`, permitindo comparar o custo de
  inferência entre modelos diferentes.
- `scripts/benchmark.sh` automatiza rodadas de teste para medir latência
  ponta-a-ponta e throughput de tokens.

## Por que três containers separados?

Isolar `ollama`, `api` e `web` reproduz um cenário realista de aplicação
full-stack conteinerizada: cada serviço tem seu próprio ciclo de build,
pode ser escalado/substituído independentemente (por exemplo, trocar o
front-end por um app React sem tocar na API ou no motor de inferência) e
facilita testar a reprodutibilidade do ambiente do zero com
`docker compose up --build`.
