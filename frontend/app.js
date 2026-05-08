let messages = [];
let providers = {};

async function sendMessage() {

    const base_url =
        document.getElementById("base_url").value;

    const api_key =
        document.getElementById("api_key").value;

    const model_name =
        document.getElementById("model_name").value;

    const payload_template =
        JSON.parse(
            document.getElementById("payload_template").value
        );

    const user_message =
        document.getElementById("message").value;

    // Add user message to history
    messages.push({
        role: "user",
        content: user_message
    });

    const response = await fetch(
        "http://127.0.0.1:8000/chat",
        {
            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                base_url,
                api_key,
                model_name,
                payload_template,
                messages
            })
        }
    );

    const data = await response.json();

    console.log("RESPONSE:", data);

    if (data.type === "chat") {

        messages.push({
            role: "assistant",
            content: data.content
        });

    }

    else if (data.type === "tool") {

        messages.push({
            role: "assistant",
            content: `Tool: ${data.tool_call.tool}\nResult: ${data.tool_result.result}`
        });

    }

    renderChat();

    // Add assistant response to history
   

    document.getElementById("message").value = "";
}

async function loadProviders() {

    const response =
        await fetch(
            "http://127.0.0.1:8000/providers"
        );

    providers = await response.json();

    const select =
        document.getElementById(
            "provider_select"
        );

    for (const providerName in providers) {

        const option =
            document.createElement("option");

        option.value = providerName;

        option.textContent = providerName;

        select.appendChild(option);
    }

    loadProviderConfig();
}
function loadProviderConfig() {

    const selectedProvider =
        document.getElementById(
            "provider_select"
        ).value;

    const providerConfig =
        providers[selectedProvider];

    document.getElementById(
        "base_url"
    ).value =
        providerConfig.base_url;

    document.getElementById(
        "payload_template"
    ).value =
        JSON.stringify(
            providerConfig.payload_template,
            null,
            2
        );
}


function renderChat() {

    const chatDiv =
        document.getElementById("chat");

    chatDiv.innerHTML = "";

    for (const msg of messages) {

        const div = document.createElement("div");

        div.className = msg.role;

        div.innerHTML =
            `<b>${msg.role}:</b><br>${marked.parse(msg.content)}`;

        chatDiv.appendChild(div);
    }

    // Auto scroll
    chatDiv.scrollTop = chatDiv.scrollHeight;
}

document
    .getElementById("provider_select")
    .addEventListener(
        "change",
        loadProviderConfig
    );

loadProviders();