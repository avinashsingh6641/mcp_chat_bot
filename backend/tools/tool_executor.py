from tools.tool_registry import TOOLS


def execute_tool(
    tool_name,
    arguments
):

    if tool_name not in TOOLS:

        return {

            "error":
            f"Tool '{tool_name}' not found"
        }

    tool_function =TOOLS[tool_name]["function"]

    try:

        result =tool_function(**arguments)

        return {

            "result": result
        }

    except Exception as e:

        return {

            "error": str(e)
        }