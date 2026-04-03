const messages = document.getElementById("messages");
const promptInput = document.getElementById("prompt");
const sendBtn = document.getElementById("sendBtn");
const languageSelect = document.getElementById("language");
const languageLabel = document.getElementById("languageLabel");
const appTitle = document.getElementById("appTitle");

const uiTranslations = {
  fr: {
    title: "Assistant Local",
    languageLabel: "Langue :",
    placeholder: "Écris ton message ici...",
    send: "Envoyer",
    emptyMessage: "Le message est vide.",
    noResponse: "Pas de réponse.",
    backendError: "Erreur backend",
    connectionError: "Erreur de connexion"
  },
  en: {
    title: "Local Assistant",
    languageLabel: "Language:",
    placeholder: "Write your message here...",
    send: "Send",
    emptyMessage: "The message is empty.",
    noResponse: "No response.",
    backendError: "Backend error",
    connectionError: "Connection error"
  }
};

function getCurrentLang() {
  return languageSelect.value || "fr";
}

function t(key) {
  const lang = getCurrentLang();
  return uiTranslations[lang][key] ?? key;
}

function updateUITranslations() {
  document.documentElement.lang = getCurrentLang();
  appTitle.textContent = t("title");
  languageLabel.textContent = t("languageLabel");
  promptInput.placeholder = t("placeholder");
  sendBtn.textContent = t("send");
}

function addMessage(role, text) {
  const div = document.createElement("div");
  div.className = `message ${role}`;
  div.textContent = text;
  messages.appendChild(div);
  messages.scrollTop = messages.scrollHeight;
}

async function sendMessage() {
  const prompt = promptInput.value.trim();
  const lang = getCurrentLang();

  if (!prompt) {
    addMessage("assistant", t("emptyMessage"));
    return;
  }

  addMessage("user", prompt);
  promptInput.value = "";

  try {
    const response = await fetch("http://127.0.0.1:8000/chat", {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({
        prompt: prompt,
        lang: lang
      })
    });

    if (!response.ok) {
      const errorText = await response.text();
      addMessage("assistant", `${t("backendError")}: ${response.status} ${errorText}`);
      return;
    }

    const data = await response.json();

    let text = data.message ?? t("noResponse");

    if (data.data && data.data.results) {
        const lines = [text];

        for (const item of data.data.results) {
            const result = item.result || {};
            let line = `${item.index}. ${item.action_name ?? "unknown"} -> ${result.message ?? "OK"}`;

            if (result.data && Array.isArray(result.data)) {
                const entries = result.data.map(entry => `   - [${entry.type}] ${entry.name}`);
                line += `\n${entries.join("\n")}`;
            }

            if (result.data && typeof result.data.stdout === "string" && result.data.stdout.trim()) {
                line += `\nstdout:\n${result.data.stdout}`;
            }

            if (result.data && typeof result.data.stderr === "string" && result.data.stderr.trim()) {
                line += `\nstderr:\n${result.data.stderr}`;
            }

            if (result.requires_confirmation) {
                line += `\nconfirmation requise`;
            }

            lines.push(line);
        }

        text = lines.join("\n");
    }

    addMessage("assistant", text);

  } catch (error) {
    addMessage("assistant", `${t("connectionError")}: ${error.message}`);
  }
}

sendBtn.addEventListener("click", sendMessage);

promptInput.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.shiftKey) {
    event.preventDefault();
    sendMessage();
  }
});

languageSelect.addEventListener("change", updateUITranslations);

updateUITranslations();