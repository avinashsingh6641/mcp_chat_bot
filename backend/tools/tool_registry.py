TOOLS = {}
def register_tool(
    name,
    description,
    parameters
):

    def decorator(func):

        TOOLS[name] = {

            "function": func,

            "description": description,

            "parameters": parameters
        }

        return func

    return decorator