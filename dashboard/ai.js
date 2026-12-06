const isLocalPreview = ["127.0.0.1", "localhost"].includes(window.location.hostname);
const AI_API_URL = document.body.dataset.aiApi || (isLocalPreview ? "http://127.0.0.1:8000/api/ai/chat" : "/api/ai/chat");

const aiState = {
  open: false,
  loading: false,
  history: [],
};

const aiLauncher = document.querySelector("#ai-launcher");
const aiPanel = document.querySelector("#ai-panel");
const aiClose = document.querySelector("#ai-close");
const aiMessages = document.querySelector("#ai-messages");
const aiForm = document.querySelector("#ai-form");
const aiInput = document.querySelector("#ai-input");
const aiSend = document.querySelector("#ai-send");
const aiQuick = document.querySelector("#ai-quick");

const quickQuestions = [
  "GMV 和实付有什么区别？",
  "当前退款率是多少？",
  "商品排行 Top 5",
  "用户分层情况如何？",
  "行为转化漏斗怎么样？",
];

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function formatMessage(value) {
  return escapeHtml(value)
    .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
    .replace(/`(.+?)`/g, "<code>$1</code>")
    .replaceAll("\n", "<br>");
}

function scrollAIToBottom() {
  aiMessages.scrollTop = aiMessages.scrollHeight;
}

function addMessage(role, content, source = "") {
  const row = document.createElement("div");
  row.className = `ai-msg ${role}`;
  const bubble = document.createElement("div");
  bubble.className = "ai-bubble";
  bubble.innerHTML = formatMessage(content);
  if (source) {
    const badge = document.createElement("span");
    badge.className = "ai-source";
    badge.textContent = source;
    bubble.appendChild(document.createElement("br"));
    bubble.appendChild(badge);
  }
  row.appendChild(bubble);
  aiMessages.appendChild(row);
  scrollAIToBottom();
  return row;
}

function showTyping() {
  const row = document.createElement("div");
  row.className = "ai-msg assistant";
  row.id = "ai-typing-row";
  row.innerHTML = '<div class="ai-bubble"><span class="ai-typing"><i></i><i></i><i></i></span></div>';
  aiMessages.appendChild(row);
  scrollAIToBottom();
}

function hideTyping() {
  document.querySelector("#ai-typing-row")?.remove();
}

function setLoading(loading) {
  aiState.loading = loading;
  aiSend.disabled = loading;
  aiInput.disabled = loading;
  aiForm.setAttribute("aria-busy", loading ? "true" : "false");
}

function openAIPanel() {
  aiState.open = true;
  aiPanel.hidden = false;
  aiLauncher.setAttribute("aria-expanded", "true");
  if (!aiMessages.childElementCount) {
    addMessage(
      "assistant",
      "你好，我是电商数仓助手。可以询问 GMV、实付、退款率、商品排行、类目销售、用户分层和行为漏斗。\n\n当前公网演示使用生成的模拟数据，AI 调用保留为企业部署入口。",
      "演示数据",
    );
  }
  window.setTimeout(() => aiInput.focus(), 50);
}

function closeAIPanel() {
  aiState.open = false;
  aiPanel.hidden = true;
  aiLauncher.setAttribute("aria-expanded", "false");
  aiLauncher.focus();
}

async function sendQuestion(question) {
  const cleanQuestion = String(question || "").trim();
  if (!cleanQuestion || aiState.loading) return;
  if (cleanQuestion.length > 500) {
    addMessage("assistant", "问题过长，请控制在 500 个字符以内。", "提示");
    return;
  }

  addMessage("user", cleanQuestion);
  aiState.history.push({ role: "user", content: cleanQuestion });
  aiState.history = aiState.history.slice(-8);
  aiInput.value = "";
  autoResizeAIInput();
  setLoading(true);
  showTyping();

  const controller = new AbortController();
  const timeout = window.setTimeout(() => controller.abort(), 45000);

  try {
    const response = await fetch(AI_API_URL, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        question: cleanQuestion,
        history: aiState.history.slice(0, -1),
      }),
      signal: controller.signal,
    });
    const payload = await response.json();
    if (!response.ok) {
      throw new Error(payload.message || `请求失败（${response.status}）`);
    }
    hideTyping();
    const source = payload.source === "model" ? `模型 · ${payload.model}` : "演示占位";
    addMessage("assistant", payload.answer || "模型没有返回内容。", source);
    aiState.history.push({ role: "assistant", content: payload.answer || "" });
    aiState.history = aiState.history.slice(-8);
  } catch (error) {
    hideTyping();
    const message = error.name === "AbortError"
      ? "请求超时，请稍后再试。"
      : `AI 服务暂时不可用：${error.message}`;
    addMessage("assistant", message, "错误");
  } finally {
    window.clearTimeout(timeout);
    setLoading(false);
    aiInput.focus();
  }
}

function autoResizeAIInput() {
  aiInput.style.height = "auto";
  aiInput.style.height = `${Math.min(aiInput.scrollHeight, 110)}px`;
}

function initAIPanel() {
  if (!aiLauncher || !aiPanel) return;

  quickQuestions.forEach((question) => {
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = question;
    button.addEventListener("click", () => sendQuestion(question));
    aiQuick.appendChild(button);
  });

  aiLauncher.addEventListener("click", () => {
    if (aiState.open) closeAIPanel();
    else openAIPanel();
  });
  aiClose.addEventListener("click", closeAIPanel);
  aiForm.addEventListener("submit", (event) => {
    event.preventDefault();
    sendQuestion(aiInput.value);
  });
  aiInput.addEventListener("input", autoResizeAIInput);
  aiInput.addEventListener("keydown", (event) => {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      sendQuestion(aiInput.value);
    }
  });
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && aiState.open) closeAIPanel();
  });
}

initAIPanel();
