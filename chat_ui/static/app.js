(() => {
  const threadEl = document.getElementById("thread");
  const form = document.getElementById("form");
  const input = document.getElementById("input");
  const btnSend = document.getElementById("btn-send");
  const btnNew = document.getElementById("btn-new");
  const spinner = document.getElementById("spinner");
  const errorEl = document.getElementById("error");

  let threadId = null;

  function setError(msg) {
    if (!msg) {
      errorEl.hidden = true;
      errorEl.textContent = "";
      return;
    }
    errorEl.hidden = false;
    errorEl.textContent = msg;
  }

  function hideEmpty() {
    document.getElementById("empty-state")?.remove();
  }

  function appendBubble(role, text, { loading = false } = {}) {
    hideEmpty();
    const div = document.createElement("div");
    div.className = `msg msg--${role}${loading ? " loading" : ""}`;
    div.textContent = text;
    threadEl.appendChild(div);
    threadEl.scrollTop = threadEl.scrollHeight;
    return div;
  }

  function setBusy(busy) {
    btnSend.disabled = busy;
    input.disabled = busy;
    spinner.hidden = !busy;
    const label = btnSend.querySelector(".btn-label");
    if (label) label.hidden = busy;
  }

  async function sendMessage() {
    const text = input.value.trim();
    if (!text) return;
    setError("");
    appendBubble("user", text);
    input.value = "";
    input.style.height = "auto";
    const loadingBubble = appendBubble("assistant", "Thinking…", { loading: true });
    setBusy(true);

    try {
      const res = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          message: text,
          thread_id: threadId,
        }),
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) {
        const detail = data.detail || res.statusText || "Request failed";
        const msg = typeof detail === "string" ? detail : JSON.stringify(detail);
        throw new Error(msg);
      }
      threadId = data.thread_id;
      loadingBubble.classList.remove("loading");
      loadingBubble.textContent = data.reply || "";
    } catch (e) {
      loadingBubble.remove();
      setError(e.message || "Something went wrong.");
    } finally {
      setBusy(false);
      threadEl.scrollTop = threadEl.scrollHeight;
      input.focus();
    }
  }

  form.addEventListener("submit", (ev) => {
    ev.preventDefault();
    sendMessage();
  });

  input.addEventListener("keydown", (ev) => {
    if (ev.key === "Enter" && !ev.shiftKey) {
      ev.preventDefault();
      sendMessage();
    }
  });

  input.addEventListener("input", () => {
    input.style.height = "auto";
    input.style.height = `${Math.min(input.scrollHeight, 160)}px`;
  });

  btnNew.addEventListener("click", () => {
    threadId = null;
    threadEl.innerHTML = "";
    const wrap = document.createElement("div");
    wrap.className = "empty";
    wrap.id = "empty-state";
    wrap.innerHTML =
      '<span class="empty-icon">◇</span><p>Send a message to run the graph. LangSmith traces still apply if env is set.</p>';
    threadEl.appendChild(wrap);
    setError("");
    input.focus();
  });
})();
