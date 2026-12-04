const messagesEl = document.getElementById("messages");
const formEl = document.getElementById("chat-form");
const inputEl = document.getElementById("prompt-input");
const modelSelectEl = document.getElementById("model-select");
const statusEl = document.getElementById("conn-status");
const latencyEl = document.getElementById("metric-latency");
const tpsEl = document.getElementById("metric-tps");
const cpuEl = document.getElementById("metric-cpu");
const memEl = document.getElementById("metric-mem");

const history = [];

function addBubble(role, content) {
  const bubble = document.createElement("div");
  bubble.className = `bubble ${role === "user" ? "user" : "assistant"}`;
  bubble.textContent = content;
  messagesEl.appendChild(bubble);
  messagesEl.scrollTop = messagesEl.scrollHeight;
  return bubble;
}

async function loadModels() {
  try {
    const resp = await fetch("/api/models");
    if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
    const models = await resp.json();
    modelSelectEl.innerHTML = "";
    if (models.length === 0) {
      const opt = document.createElement("option");
      opt.textContent = "nenhum modelo baixado";
      modelSelectEl.appendChild(opt);
      return;
    }
    for (const m of models) {
      const opt = document.createElement("option");
      opt.value = m.name;
      opt.textContent = m.name;
      modelSelectEl.appendChild(opt);
    }
    setStatus(true);
  } catch (err) {
    setStatus(false);
  }
}

function setStatus(ok) {
  statusEl.textContent = ok ? "conectado" : "Ollama indisponível";
  statusEl.className = `status ${ok ? "ok" : "error"}`;
}

async function pollMetrics() {
  try {
    const resp = await fetch("/api/metrics");
    if (!resp.ok) return;
    const data = await resp.json();
    cpuEl.textContent = `CPU host: ${data.cpu_percent.toFixed(1)}%`;
    memEl.textContent = `memória host: ${data.memory_percent.toFixed(1)}%`;
  } catch {
    // silencioso: métricas são informativas, não bloqueiam o chat
  }
}

async function sendMessage(event) {
  event.preventDefault();
  const prompt = inputEl.value.trim();
  if (!prompt) return;

  addBubble("user", prompt);
  history.push({ role: "user", content: prompt });
  inputEl.value = "";

  const submitButton = formEl.querySelector("button");
  submitButton.disabled = true;
  const pending = addBubble("assistant", "…");

  const started = performance.now();
  try {
    const resp = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        model: modelSelectEl.value || undefined,
        messages: history,
      }),
    });
    const elapsedMs = performance.now() - started;

    if (!resp.ok) {
      const errBody = await resp.json().catch(() => ({}));
      pending.textContent = `Erro: ${errBody.detail || resp.statusText}`;
      return;
    }

    const data = await resp.json();
    pending.textContent = data.message.content;
    history.push({ role: "assistant", content: data.message.content });

    latencyEl.textContent = `latência: ${elapsedMs.toFixed(0)} ms`;
    tpsEl.textContent = `tokens/s: ${data.tokens_per_second ?? "—"}`;
  } catch (err) {
    pending.textContent = "Erro ao contatar a API.";
  } finally {
    submitButton.disabled = false;
  }
}

formEl.addEventListener("submit", sendMessage);

loadModels();
pollMetrics();
setInterval(pollMetrics, 5000);
