let messages = [];
let providers = {};

function sleep(ms) {

    return new Promise(resolve =>
        setTimeout(resolve, ms)
    );
}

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
    // NORMAL CHAT
    if (data.type === "chat") {

            messages.push({
                role: "assistant",
                content: data.content
            });

        }


    // AGENT FLOW
    else if (data.type === "agent") {

        for (const step of data.steps) {

            messages.push({

                role: "assistant",

                type: step.type,

                content: step.content
            });

            renderChat();

            // Fake streaming delay
            await sleep(1200);
        }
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

        const div =
            document.createElement("div");


        // Base class
        div.className = msg.role;


        // Agent step styling
        if (msg.type === "thinking") {

            div.classList.add("thinking");
        }

        if (msg.type === "tool_call") {

            div.classList.add("tool-call");
        }

        if (msg.type === "tool_result") {

            div.classList.add("tool-result");
        }

        if (msg.type === "final") {

            div.classList.add("final-response");
        }


        // Message HTML
        div.innerHTML =
            `<b>${msg.role}:</b><br>${marked.parse(msg.content)}`;


        chatDiv.appendChild(div);
    }

    // Auto scroll
    chatDiv.scrollTop =
        chatDiv.scrollHeight;
}

document
    .getElementById("provider_select")
    .addEventListener(
        "change",
        loadProviderConfig
    );

loadProviders();