# Custom adapter (placeholder)
import requests


def send_chat_request(
    base_url,
    api_key,
    model_name,
    payload_template,
    messages
):


    # Create payload dynamically
    payload = replace_variables(
        payload_template,
        {
            "MODEL_NAME": model_name,
            "MESSAGES": messages
        }
    )

    print(f"replace variabels  -- {payload}")

    headers = {
        "Content-Type": "application/json",
        "HTTP-Referer": "http://localhost",
        "X-Title": "MCP ChatBot"
    }

    # Optional auth
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    response = requests.post(
        base_url,
        json=payload,
        headers=headers
    )

    data = response.json()

    print(f"repsonse data --{data}")

    return extract_response_text(data)


def replace_variables(obj, variables):

    if isinstance(obj, dict):

        new_dict = {}

        for k, v in obj.items():
            new_dict[k] = replace_variables(
                v,
                variables
            )

        return new_dict

    elif isinstance(obj, list):

        return [
            replace_variables(i, variables)
            for i in obj
        ]

    elif isinstance(obj, str):

        # Full variable replacement
        if obj.startswith("{{") and obj.endswith("}}"):

            variable_name = obj[2:-2]

            if variable_name in variables:
                return variables[variable_name]

        # Partial string replacement
        for key, value in variables.items():

            if isinstance(value, str):

                obj = obj.replace(
                    f"{{{{{key}}}}}",
                    value
                )

        return obj

    return obj

    if isinstance(obj, dict):
        return {
            k: replace_variables(v, variables)
            for k, v in obj.items()
        }

    elif isinstance(obj, list):
        return [
            replace_variables(i, variables)
            for i in obj
        ]

    elif isinstance(obj, str):

        for key, value in variables.items():
            obj = obj.replace(f"{{{{{key}}}}}", value)

        return obj

    return obj


def extract_response_text(data):

    """
    Generic extraction.
    Later we will make this configurable too.
    """

    try:
        return data["choices"][0]["message"]["content"]

    except:
        return str(data)


