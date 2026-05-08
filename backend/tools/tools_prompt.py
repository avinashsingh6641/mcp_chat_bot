from tools.tool_registry import TOOLS


def build_tool_system_prompt():

    tool_descriptions = []

    for tool_name, tool_info in TOOLS.items():

        description =tool_info["description"]

        parameters =tool_info["parameters"]

        tool_text = f"""
                    Tool Name: {tool_name}

                    Description:
                    {description}

                    Parameters:
                    {parameters}
                """

        tool_descriptions.append(tool_text)

    return f"""
        You are an AI assistant with access to tools.

        AVAILABLE TOOLS:

        {''.join(tool_descriptions)}

        RULES:

        1. If a tool is required, respond ONLY in JSON:

        {{
        "tool": "tool_name",
        "arguments": {{
            ...
        }}
        }}

        2. If NO tool is required, respond with NORMAL assistant text.

        3. NEVER return empty JSON.

        4. NEVER return errors like {""}.

        5. Be helpful and answer normally for greetings, conversations, explanations.

        6. Only use JSON when a tool is clearly needed.

        EXAMPLES:

        User: hello
        Assistant: Hello! How can I help you today?

        User: what is 5 * 5
        Assistant:
        {{
        "tool": "calculator",
        "arguments": {{
            "a": 5,
            "b": 5,
            "operation": "multiply"
        }}
        }}
    """

    # return f"""
    #     You are an AI assistant with access to tools.

    #     AVAILABLE TOOLS:

    #     {''.join(tool_descriptions)}

    #     If a tool is needed,
    #     respond ONLY in JSON format.

    #     Example:

    #     {{
    #     "tool": "calculator",
    #     "arguments": {{
    #         "a": 10,
    #         "b": 5,
    #         "operation": "multiply"
    #     }}
    #     }}

    #     Do not explain.
    #     Do not add markdown.
    #     Return ONLY JSON.
    # """