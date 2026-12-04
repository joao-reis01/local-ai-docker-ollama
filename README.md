# Local AI — Docker + Ollama

![CI](https://github.com/joao-reis01/local-ai-docker-ollama/actions/workflows/ci.yml/badge.svg)

Ambiente de IA local: execução de LLMs (ex.: **Gemma**) via **Ollama**,
orquestrado com **Docker Compose**, exposto através de uma **API REST em
FastAPI** e consumido por uma interface de chat web simples. O objetivo é
explorar inferência local, consumo de recursos e reprodutibilidade de
ambiente em um cenário conteinerizado full-stack.

## Arquitetura

```
Browser  →  web (Nginx, :8080)  →  api (FastAPI, :8000)  →  ollama (:11434)
```

Detalhes completos em [`docs/architecture.md`](docs/architecture.md).

## Pré-requisitos

- [Docker](https://docs.docker.com/get-docker/) e Docker Compose v2
- ~4 GB livres de RAM/disco para rodar um modelo pequeno (ex.: `gemma:2b`)
- No Windows, os scripts em `scripts/*.sh` devem ser executados via **Git
  Bash** (incluso no Git for Windows) ou **WSL**

## Subindo o ambiente

```bash
# build + sobe os três serviços
docker compose up --build -d

# baixa o modelo padrão dentro do container do Ollama
scripts/pull-models.sh gemma:2b

# verifica se tudo está de pé
scripts/health-check.sh
```

Acesse a interface de chat em **http://localhost:8080**.
A API fica disponível em **http://localhost:8000** (docs interativas em
`/docs`).

## Variáveis de ambiente

Copie `.env.example` para `.env` e ajuste se necessário:

| Variável        | Padrão      | Descrição                                   |
|-----------------|-------------|----------------------------------------------|
| `DEFAULT_MODEL` | `gemma:2b`  | Modelo usado quando a requisição não informa um. |

## Endpoints da API

| Método | Rota             | Descrição                                              |
|--------|------------------|---------------------------------------------------------|
| GET    | `/health`        | Status da API e se o Ollama está acessível.             |
| GET    | `/api/models`    | Lista os modelos já baixados no Ollama.                 |
| POST   | `/api/generate`  | Gera texto a partir de um `prompt` (completion simples). |
| POST   | `/api/chat`      | Conversa com histórico de mensagens (`role` + `content`).|
| GET    | `/api/metrics`   | Uso de CPU/memória do host onde a API roda.             |

Exemplo:

```bash
curl -X POST http://localhost:8000/api/generate \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Explique o que é Docker em uma frase."}'
```

A resposta inclui `tokens_per_second` e `eval_duration_ms`, úteis para
comparar o custo de inferência entre modelos e configurações de hardware.

## Benchmark de inferência

```bash
scripts/benchmark.sh gemma:2b "Explique o que é um container."
```

Roda múltiplas chamadas a `/api/generate` e reporta latência ponta-a-ponta
e throughput de tokens por segundo.

## Desenvolvimento e testes da API

```bash
cd api
pip install -r requirements.txt -r requirements-dev.txt
ruff check .
pytest -q
```

Os testes usam mocks para o cliente do Ollama, então rodam sem precisar de
Docker nem de um modelo baixado.

## Estrutura do projeto

```
.
├── docker-compose.yml
├── api/              # FastAPI: orquestra o Ollama, expõe métricas
│   ├── app/
│   └── tests/
├── web/               # Nginx + chat estático (HTML/CSS/JS)
├── scripts/           # pull-models, health-check, benchmark
└── docs/              # notas de arquitetura
```

## Possíveis evoluções

- Suporte a streaming de tokens (SSE) em vez de respostas agregadas.
- Aceleração por GPU (bloco comentado em `docker-compose.yml`).
- Autenticação na API antes de expor publicamente.

## Licença

[MIT](LICENSE)
