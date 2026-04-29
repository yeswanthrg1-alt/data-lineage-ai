import anthropic
import json
from typing import List, Dict
from .parser import TableLineage

SYSTEM_PROMPT = """You are a senior data engineer specializing in data lineage and governance.
Given SQL transformation steps, provide brief business descriptions for each target table.
Focus on what the data represents and why the transformation exists.
Be concise — max 8 words per description."""


def enhance_lineage(lineages: List[TableLineage], api_key: str = None) -> Dict[str, str]:
    client = anthropic.Anthropic(api_key=api_key) if api_key else anthropic.Anthropic()

    lineage_summary = "\n".join([
        f"- {l.target_table}: derived from {', '.join(l.source_tables) or 'raw input'} | SQL: {l.sql_snippet[:150]}"
        for l in lineages
    ])

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        system=[{
            "type": "text",
            "text": SYSTEM_PROMPT,
            "cache_control": {"type": "ephemeral"},
        }],
        messages=[{
            "role": "user",
            "content": (
                f"Generate a short business description (max 8 words) for each target:\n\n"
                f"{lineage_summary}\n\n"
                f'Respond as JSON only: {{"table_name": "description"}}'
            ),
        }],
    )

    text = response.content[0].text
    start = text.find("{")
    end = text.rfind("}") + 1
    if start >= 0 and end > start:
        try:
            return json.loads(text[start:end])
        except json.JSONDecodeError:
            pass
    return {}
