# MCP ChatBot — Code Flow / Execution Steps

This document describes how requests flow through the backend and how the frontend renders the result.

---

## 1) Frontend UI (frontend/index.html)

### 1.1 Page elements
- `provider_select`: dropdown to choose a provider.
- Inputs:
  - `base_url`
  - `api_key`
  - `model_name`
  - `payload_template` (textarea; JSON template)
- `message`: user input textarea.
- `Send` button calls `sendMessage()`.
- `chat`: container where conversation/agent steps are rendered.

### 1.2 Dependencies
- Loads `marked` (Markdown parser) from CDN.
- Loads local `frontend/app.js`.

---

## 2) Frontend logic (frontend/app.js)

### 2.1 Global state
- `messages = []`: local chat history.
- `providers = {}`: provider configs from backend.

### 2.2 Load providers
- `loadProviders()` fetches `GET http://127.0.0.1:8000/providers`
- Populates `provider_select` with provider names.
- Calls `loadProviderConfig()`.

### 2.3 Apply provider config
- `loadProviderConfig()` reads selected provider name and sets:
  - `base_url`
  - `payload_template` (stringified JSON from `providerConfig.payload_template`)

### 2.4 Send message
- `sendMessage()`:
  1. Reads values from input fields.
  2. Parses `payload_template` via `JSON.parse(...)`.
  3. Reads `user_message`.
  4. Appends `{ role: 'user', content: user_message }` to `messages`.
  5. Calls backend:
     - `POST http://127.0.0.1:8000/chat`
     - body contains: `base_url`, `api_key`, `model_name`, `payload_template`, `messages`.
  6. Reads JSON response `data`.

### 2.5 Response handling
- If `data.type === 'chat'`:
  - Append assistant message:
    - `{ role: 'assistant', content: data.content }`
- Else if `data.type === 'agent'`:
  - Iterate over `data.steps`.
  - For each step, push a message shaped like:
    - `{ role: 'assistant', type: step.type, content: step.content }`
  - Calls `renderChat()` after each step.
  - Waits `sleep(1200)` to simulate streaming/step-by-step progress.

### 2.6 Render
- `renderChat()` clears `#chat`, then for each `msg`:
  - Creates a `div` with class `msg.role`.
  - If `msg.type` exists, adds CSS classes:
    - `thinking`, `tool-call`, `tool-result`, `final-response`.
  - Renders HTML:
    - `<b>${msg.role}:</b><br>${marked.parse(msg.content)}`
  - Auto-scrolls to bottom.

---

## 3) Backend API (backend/main.py)

### 3.1 Server setup
- Uses FastAPI.
- Enables permissive CORS for all origins.

### 3.2 Data model: `ChatRequest`
Incoming body for `/chat`:
- `base_url: str`
- `api_key: str`
- `model_name: str`
- `payload_template: dict`
- `messages: list`

### 3.3 `GET /tools`
- Builds and returns a JSON object describing available tools from `TOOLS`:
  - Each tool includes:
    - `description`
    - `parameters`

### 3.4 `GET /providers`
- Reads `backend/configs/provider.json`.
- Returns its JSON contents.

---

## 4) The core endpoint: `POST /chat`

### 4.1 Compose system prompt
- `system_prompt = build_tool_system_prompt()`
- Creates a new `messages` array:
  - First element is `{ role: 'system', content: system_prompt }`
  - Followed by `req.messages` (the prior conversation history from the frontend)

### 4.2 First LLM call
- Calls:
  - `send_chat_request(base_url, api_key, model_name, payload_template, messages)`

This is the “LLM decides whether a tool is needed” step.

### 4.3 Parse tool decision
- `response` is the raw LLM output string.
- Server attempts:
  - `tool_request = json.loads(response)`

If JSON parsing succeeds and the parsed object contains `"tool"`, the backend runs the tool flow.

### 4.4 Agent/tool execution flow
When `tool_request` includes `tool`:
1. Initialize `steps = []`.
2. Append step:
   - `thinking`: “Analyzing request...”
3. Append step:
   - `tool_call`: “Calling {tool} tool...”
4. Execute tool:
   - `tool_result = execute_tool(tool_request['tool'], tool_request['arguments'])`
5. Append step:
   - `tool_result`: stringified `tool_result`

### 4.5 Second LLM call (final answer)
- Builds `tool_result_message` as a `system` message that includes:
  - which tool executed successfully
  - the tool result payload
- Builds `final_messages`:
  - original `messages`
  - plus:
    - an assistant message containing the *raw* first LLM `response`
    - plus the `tool_result_message`
- Calls `send_chat_request(...)` again with `final_messages`.
- Appends `final` step.

### 4.6 Return shape to frontend
- If tool flow occurred:
  - returns:
    ```json
    {"type":"agent","steps":[ ... ]}
    ```
- Otherwise (or if JSON parsing/tool flow fails):
  - returns:
    ```json
    {"type":"chat","content": response}
    ```

---

## 5) Tool plumbing

### 5.1 Tool registry (backend/tools/tool_registry.py)
- Global dict: `TOOLS = {}`
- `register_tool(name, description, parameters)` is a decorator.
- Decorated functions add entries into `TOOLS` like:
  - `TOOLS[name] = { "function": func, "description": ..., "parameters": ... }`

### 5.2 Tools prompt builder (backend/tools/tools_prompt.py)
- `build_tool_system_prompt()`:
  - iterates over `TOOLS` and formats their:
    - name
    - description
    - parameters
  - returns a system instruction that tells the model:
    - provide JSON only when a tool is required:
      ```json
      {"tool":"tool_name","arguments":{...}}
      ```
    - otherwise answer normally as text.

### 5.3 Tool execution (backend/tools/tool_executor.py)
- `execute_tool(tool_name, arguments)`:
  1. checks `tool_name in TOOLS`
  2. looks up tool function: `tool_function = TOOLS[tool_name]['function']`
  3. calls the function using `tool_function(**arguments)`
  4. returns:
     - `{ "result": result }`
     - or `{ "error": str(e) }` on exception

### 5.4 Example tool: calculator (backend/tools/calculator.py)
Registered as `calculator`:
- supports operations:
  - add, subtract, multiply, divide
- divide by zero returns string message.

---

## 6) LLM adapter: sending requests (backend/llm/custom_adapter.py)

### 6.1 Build payload from template
- `payload = replace_variables(payload_template, {"MODEL_NAME": model_name, "MESSAGES": messages})`

The template system supports:
- Full replacement when a string equals `{{VAR_NAME}}`
- Partial replacement when `{{VAR_NAME}}` appears inside larger strings.

### 6.2 Headers
- Always sets:
  - `Content-Type: application/json`
  - `HTTP-Referer`
  - `X-Title`
- If `api_key` is provided, sets:
  - `Authorization: Bearer {api_key}`

### 6.3 HTTP call
- `requests.post(base_url, json=payload, headers=headers)`

### 6.4 Extract response text
- `extract_response_text(data)` returns:
  - `data['choices'][0]['message']['content']`
- If that structure is missing, returns `str(data)`.

---

## 7) End-to-end summary (one user request)

1. User types a message in the browser.
2. Browser sends `messages + provider parameters` to `POST /chat`.
3. Backend builds a tool-aware system prompt and calls the LLM.
4. LLM returns either:
   - normal text (`type='chat'`), or
   - JSON describing a tool call (`type='agent'` flow).
5. If tool JSON is returned:
   - backend executes the requested tool
   - backend calls the LLM again with tool results included
6. Backend returns either `chat` content or `agent` step list.
7. Frontend renders step-by-step UI for `agent` flow, otherwise renders a single assistant message.

