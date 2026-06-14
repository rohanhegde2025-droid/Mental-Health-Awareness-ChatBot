const chatBox = document.getElementById("chat-box");
const userInput = document.getElementById("user-input");
const sendBtn = document.getElementById("send-btn");

function appendMessage(text, sender, type) {
    const msg = document.createElement("div");
    msg.classList.add("message", sender);
    if (type === "crisis") {
        msg.classList.add("crisis");
    }
    msg.textContent = text;
    chatBox.appendChild(msg);
    chatBox.scrollTop = chatBox.scrollHeight;
    return msg;
}

function showTypingIndicator() {
    const typing = document.createElement("div");
    typing.classList.add("message", "bot", "typing");
    typing.id = "typing-indicator";
    typing.innerHTML = "<span></span><span></span><span></span>";
    chatBox.appendChild(typing);
    chatBox.scrollTop = chatBox.scrollHeight;
}

function removeTypingIndicator() {
    const typing = document.getElementById("typing-indicator");
    if (typing) typing.remove();
}

async function sendMessage() {
    const message = userInput.value.trim();
    if (!message) return;

    appendMessage(message, "user");
    userInput.value = "";
    sendBtn.disabled = true;
    showTypingIndicator();

    try {
        const response = await fetch("/chat", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ message })
        });

        const data = await response.json();
        removeTypingIndicator();
        appendMessage(data.reply, "bot", data.type);
    } catch (err) {
        removeTypingIndicator();
        appendMessage("Sorry, something went wrong. Please try again.", "bot");
    } finally {
        sendBtn.disabled = false;
        userInput.focus();
    }
}

function sendQuick(text) {
    userInput.value = text;
    sendMessage();
}

userInput.addEventListener("keypress", function (e) {
    if (e.key === "Enter") {
        sendMessage();
    }
});
