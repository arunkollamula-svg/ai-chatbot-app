const messagesEl = document.getElementById("messages");
const formEl = document.getElementById("composer-form");
const inputEl = document.getElementById("prompt-input");
const sendBtn = document.getElementById("send-btn");

const history = [];

function clearEmptyState() {
  const empty = messagesEl.querySelector(".empty-state");
  if (empty) empty.remove();
}

function addMessage(role, text) {
  clearEmptyState();
  const row = document.createElement("div");
  row.className = `msg-row ${role}`;
  const bubble = document.createElement("div");
  bubble.className = "bubble";
  bubble.textContent = text;
  row.appendChild(bubble);
  messagesEl.appendChild(row);
  messagesEl.scrollTop = messagesEl.scrollHeight;
  return bubble;
}

function addLoader() {
  clearEmptyState();
  const row = document.createElement("div");
  row.className = "msg-row assistant";
  row.innerHTML = `<div class="bubble"><div class="typing"><span></span><span></span><span></span></div></div>`;
  messagesEl.appendChild(row);
  messagesEl.scrollTop = messagesEl.scrollHeight;
  return row;
}

function autoResize() {
  inputEl.style.height = "auto";
  inputEl.style.height = `${inputEl.scrollHeight}px`;
}

function updateSendState() {
  sendBtn.disabled = inputEl.value.trim().length === 0;
}

inputEl.addEventListener("input", () => {
  autoResize();
  updateSendState();
});

inputEl.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    formEl.requestSubmit();
  }
});

formEl.addEventListener("submit", async (e) => {
  e.preventDefault();
  const text = inputEl.value.trim();
  if (!text) return;

  addMessage("user", text);
  inputEl.value = "";
  autoResize();
  updateSendState();

  const loaderRow = addLoader();

  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: text, history }),
    });

    if (!res.ok) {
      const data = await res.json();
      loaderRow.remove();
      const bubble = addMessage("assistant", data.error || "Something went wrong.");
      bubble.classList.add("error-text");
      return;
    }

    loaderRow.remove();
    const bubble = addMessage("assistant", "");
    bubble.classList.add("markdown");

    const reader = res.body.getReader();
    const decoder = new TextDecoder();
    let full = "";

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      full += decoder.decode(value, { stream: true });
      bubble.innerHTML = DOMPurify.sanitize(marked.parse(full));
      messagesEl.scrollTop = messagesEl.scrollHeight;
    }

    history.push({ role: "user", text });
    history.push({ role: "model", text: full });
  } catch (err) {
    loaderRow.remove();
    const bubble = addMessage("assistant", "Network error — is the server running?");
    bubble.classList.add("error-text");
  }
});

updateSendState();
