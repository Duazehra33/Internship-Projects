/**
 * App controller: wires UI ↔ backend ↔ speech layer.
 */
document.addEventListener("DOMContentLoaded", () => {
  const micBtn       = document.getElementById("micBtn");
  const statusEl     = document.getElementById("status");
  const textInput    = document.getElementById("textInput");
  const sendBtn      = document.getElementById("sendBtn");
  const chatEl       = document.getElementById("chat");
  const devicesEl    = document.getElementById("devices");
  const logsEl       = document.getElementById("logs");
  const clearLogsBtn = document.getElementById("clearLogs");
  const emailPanel   = document.getElementById("emailPanel");
  const emailTo      = document.getElementById("emailTo");
  const emailSubject = document.getElementById("emailSubject");
  const emailBody    = document.getElementById("emailBody");
  const emailSend    = document.getElementById("emailSend");
  const emailCancel  = document.getElementById("emailCancel");

  let listening = false;

  // ------------------------------------------------------------------
  // Chat helpers
  // ------------------------------------------------------------------
  function addMessage(text, who, meta) {
    const div = document.createElement("div");
    div.className = `msg ${who}`;
    div.textContent = text;
    if (meta) {
      const span = document.createElement("span");
      span.className = "meta";
      span.textContent = meta;
      div.appendChild(span);
    }
    chatEl.appendChild(div);
    chatEl.scrollTop = chatEl.scrollHeight;
  }

  function setStatus(text) {
    statusEl.textContent = text;
  }

  // ------------------------------------------------------------------
  // Backend calls
  // ------------------------------------------------------------------
  async function sendCommand(text) {
    if (!text.trim()) return;
    addMessage(text, "user");
    try {
      const res = await fetch("/api/command", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text }),
      });
      const data = await res.json();

      const meta = `intent: ${data.intent} · confidence: ${data.confidence}`;
      addMessage(data.speech, "bot", meta);
      Speech.speak(data.speech);

      if (data.action === "open_url" && data.url) {
        window.open(data.url, "_blank");
      } else if (data.action === "open_email_form") {
        emailPanel.hidden = false;
        emailTo.focus();
      } else if (data.action === "smarthome") {
        renderDevices(data.devices || []);
      }

      if (data.action === "exit") {
        setStatus("Session ended. Refresh to restart.");
      }

      refreshLogs();
    } catch (err) {
      console.error(err);
      addMessage("Sorry, the server had an error.", "bot");
    }
  }

  async function loadDevices() {
    try {
      const res = await fetch("/api/devices");
      const data = await res.json();
      renderDevices(data.devices || []);
    } catch (e) { console.error(e); }
  }

  function renderDevices(devices) {
    devicesEl.innerHTML = "";
    devices.forEach(d => {
      const el = document.createElement("div");
      el.className = `device ${d.state === "on" ? "on" : ""}`;
      el.innerHTML = `
        <div class="name">${d.name}</div>
        <div class="state">${d.type} · ${d.state}</div>
      `;
      devicesEl.appendChild(el);
    });
  }

  async function refreshLogs() {
    try {
      const res = await fetch("/api/logs");
      const data = await res.json();
      logsEl.innerHTML = "";
      (data.logs || []).slice().reverse().forEach(l => {
        const li = document.createElement("li");
        const t = l.timestamp ? l.timestamp.replace("T", " ").slice(0, 19) : "";
        li.innerHTML = `<b>${l.user}</b> → ${l.intent} <span style="opacity:.6">(${t})</span>`;
        logsEl.appendChild(li);
      });
    } catch (e) { console.error(e); }
  }

  // ------------------------------------------------------------------
  // Speech recognition wiring
  // ------------------------------------------------------------------
  const ok = Speech.init({
    onResult: (text) => {
      addMessage(text, "user");
      sendCommand(text);
    },
    onEnd: () => {
      listening = false;
      micBtn.classList.remove("listening");
      micBtn.querySelector(".mic-label").textContent = "Start Listening";
      setStatus("Idle");
    },
    onError: (err) => {
      listening = false;
      micBtn.classList.remove("listening");
      micBtn.querySelector(".mic-label").textContent = "Start Listening";
      setStatus(`Mic error: ${err}`);
      if (err === "not-allowed") {
        addMessage("Microphone permission denied. Please allow mic access.", "bot");
      }
    },
  });

  if (!ok) {
    micBtn.disabled = true;
    micBtn.querySelector(".mic-label").textContent = "Speech not supported";
    setStatus("Browser doesn't support speech recognition — use text input.");
  }

  micBtn.addEventListener("click", () => {
    if (!ok) return;
    if (!listening) {
      if (Speech.start()) {
        listening = true;
        micBtn.classList.add("listening");
        micBtn.querySelector(".mic-label").textContent = "Stop Listening";
        setStatus("Listening…");
      } else {
        setStatus("Could not start mic.");
      }
    } else {
      Speech.stop();
    }
  });

  sendBtn.addEventListener("click", () => {
    const t = textInput.value.trim();
    if (t) { textInput.value = ""; sendCommand(t); }
  });
  textInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter") sendBtn.click();
  });

  // ------------------------------------------------------------------
  // Email form
  // ------------------------------------------------------------------
  emailSend.addEventListener("click", async () => {
    const payload = {
      to: emailTo.value.trim(),
      subject: emailSubject.value.trim(),
      body: emailBody.value.trim(),
    };
    if (!payload.to) { alert("Recipient email required"); return; }
    try {
      const res = await fetch("/api/email", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await res.json();
      addMessage(data.speech, "bot", "email");
      Speech.speak(data.speech);
      if (data.ok) {
        emailPanel.hidden = true;
        emailTo.value = emailSubject.value = emailBody.value = "";
      }
    } catch (e) { console.error(e); }
  });
  emailCancel.addEventListener("click", () => { emailPanel.hidden = true; });

  // ------------------------------------------------------------------
  // Logs
  // ------------------------------------------------------------------
  clearLogsBtn.addEventListener("click", async () => {
    await fetch("/api/logs", { method: "DELETE" });
    refreshLogs();
  });

  // ------------------------------------------------------------------
  // Boot
  // ------------------------------------------------------------------
  addMessage("Hi! I'm your voice assistant. Tap the mic or type a command.", "bot");
  loadDevices();
  refreshLogs();
});