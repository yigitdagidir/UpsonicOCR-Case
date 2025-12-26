from upsonic import Agent, Task
import json
def extract_fields(raw_text : str, fields: dict) -> dict:
    """Uses an agent to extract fields from raw OCR text.

        Args:
            raw_text (str): The raw OCR text extracted from the document.
            fields (dict): A dictionary of field definitions to extract.
        Returns:
        {"field_id": "extracted_value", ...}

    How it works:
    1. Constructs a prompt that describes the fields to extract.
    2. Uses an agent to process the prompt and raw text.
    3. Returns the extracted fields as a dictionary.
    """

    agent = Agent(
        name="Field Extractor",
        model="openai/gpt-4o"
    )

    field_descriptions = []
    for field_id , field_def in fields.items():
        field_descriptions.append(
            f"- {field_id}: {field_def['name']} ({field_def['type']}) - {field_def['description']}"
        )

    fields_text = "\n".join(field_descriptions)

    # Construct the prompt for the agent
    prompt = f"""
## OCR Text:
{raw_text}

## Fields to Extract:
{fields_text}

## Instructions:
- Return only value for each field in JSON format.
- If a field is not found, return "Not Found" as its value.
- Ensure the format is strictly JSON and properly formatted.
- Format : {{"field_id": "extracted_value", ...}}
"""

    task = Task(description=prompt)
    result = agent.do(task)
    return _parse_agent_response(result, fields)

def _parse_agent_response(result, fields: dict) -> dict:
    """Parses the agent's response to extract field values."""
    # result bir obje, text içeriğini alalım
    response_text = str(result)

    # Markdown code block varsa temizle
    if "```json" in response_text:
        response_text = response_text.split("```json")[1].split("```")[0]
    elif "```" in response_text:
        response_text = response_text.split("```")[1].split("```")[0]

    response_text = response_text.strip()

    try:
        parsed = json.loads(response_text)
        return parsed
    except json.JSONDecodeError:
        # Parse edilemezse boş dict dön
        return {field_id: "PARSE_HATASI" for field_id in fields.keys()}