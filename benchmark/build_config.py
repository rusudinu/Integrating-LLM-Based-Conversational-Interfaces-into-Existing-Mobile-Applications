"""Freeze the Geneva chat configuration as it was during the survey (app commit
5f96b9cf, 17 Jan 2026) into OpenAI-shaped files the eval runner sends.

Inputs (extracted from the app repository at that commit):
  config/gemini_declarations_2026-01.json  FunctionDeclaration.toJson() of the 41 tools
  config/chat_service_2026-01.dart.txt      chat_service.dart (system prompt, schema, settings)
Outputs:
  config/tools.json            OpenAI `tools` (JSON Schema with lowercase types)
  config/system_<lang>.txt     the system prompt rendered for romanian and english
  config/response_schema.json  the structured reply the app asked for
  config/settings.json         temperature and max tokens the app used
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).parent
CONFIG = HERE / "config"


def lower_types(node):
    """Gemini's OpenAPI subset spells types in capitals; JSON Schema does not."""
    if isinstance(node, dict):
        out = {}
        for key, value in node.items():
            if key == "type" and isinstance(value, str):
                out[key] = value.lower()
            else:
                out[key] = lower_types(value)
        return out
    if isinstance(node, list):
        return [lower_types(v) for v in node]
    return node


def build_tools():
    declarations = json.loads((CONFIG / "gemini_declarations_2026-01.json").read_text())
    tools = []
    for d in declarations:
        function = {"name": d["name"], "description": d["description"]}
        params = d.get("parameters")
        function["parameters"] = lower_types(params) if params else {"type": "object", "properties": {}}
        tools.append({"type": "function", "function": function})
    (CONFIG / "tools.json").write_text(json.dumps(tools, indent=2, ensure_ascii=False))
    return len(tools)


def build_prompts():
    source = (CONFIG / "chat_service_2026-01.dart.txt").read_text()
    match = re.search(r"static Content _buildSystemInstruction\(String preferredLanguage\) \{\s*final instruction = '''(.*?)''';", source, re.S)
    template = match.group(1)
    for language in ("romanian", "english"):
        (CONFIG / f"system_{language}.txt").write_text(template.replace("$preferredLanguage", language))
    temperature = float(re.search(r"_temperature = ([0-9.]+);", source).group(1))
    max_tokens = int(re.search(r"_maxOutputTokens = (\d+);", source).group(1))
    (CONFIG / "settings.json").write_text(json.dumps({"temperature": temperature, "max_tokens": max_tokens,
                                                      "app_commit": "5f96b9cf5e8f5f6184b4b62fa26f2774238768cd"}, indent=2))
    schema = {
        "type": "object",
        "properties": {
            "content": {"type": "string", "description": "Main response text in markdown format"},
            "followUpQuestions": {
                "type": "array",
                "description": "Array of exactly 2 contextual follow-up questions in the user's language",
                "items": {"type": "string"},
            },
        },
    }
    (CONFIG / "response_schema.json").write_text(json.dumps(schema, indent=2))
    return temperature, max_tokens


if __name__ == "__main__":
    n = build_tools()
    temperature, max_tokens = build_prompts()
    print(f"{n} tools, temperature {temperature}, max_tokens {max_tokens}")
