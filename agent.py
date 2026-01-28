


# from google import genai
# import os
# from dotenv import load_dotenv
# import json
# import requests

# # ---------------- LOAD ENV ----------------
# load_dotenv()

# API_KEY = os.getenv("GEMINI_API_KEY")
# if not API_KEY:
#     raise ValueError("GEMINI_API_KEY is not set")

# # ---------------- GEMINI CLIENT ----------------
# client = genai.Client(api_key=API_KEY)

# # ---------------- TOOL ----------------
# def get_weather(city: str) -> str:
#     url = f"https://wttr.in/{city.lower()}?format=%C+%t"
#     response = requests.get(url, timeout=10)

#     if response.status_code == 200:
#         return f"The weather in {city} is {response.text}"
#     return f"Could not fetch weather for {city}"

# TOOLS = {
#     "get_weather": get_weather
# }

# # ---------------- JSON EXTRACTOR ----------------
# def extract_json(text: str) -> str:
#     """
#     Extracts the first valid JSON object from model output,
#     even if wrapped in ```json fences or extra text.
#     """
#     start = text.find("{")
#     end = text.rfind("}")

#     if start == -1 or end == -1:
#         raise ValueError("No JSON found in model output")

#     return text[start:end + 1]

# # ---------------- SYSTEM PROMPT ----------------
# SYSTEM_PROMPT = """
# You are an expert AI assistant.

# Solve the user's query correctly.
# Think step-by-step internally, but DO NOT reveal your chain of thought.

# If a tool is required, return ONLY this JSON:
# {
#   "tool": "<tool_name>",
#   "tool_input": "<input>"
# }

# If no tool is required, return ONLY this JSON:
# {
#   "result": "final answer as a string",
#   "explanation": "short, clear explanation for the user"
# }

# Available tools:
# - get_weather: Takes city name as input and returns the weather.
# """

# # ---------------- INTERACTIVE LOOP ----------------
# print("🤖 Gemini Agent is running. Type 'exit' to quit.\n")

# while True:
#     user_input = input("> ")

#     if user_input.lower() in ["exit", "quit"]:
#         print("👋 Goodbye!")
#         break

#     # -------- FIRST MODEL CALL --------
#     response = client.models.generate_content(
#         model="gemini-2.5-flash",
#         contents=f"{SYSTEM_PROMPT}\nUser input: {user_input}"
#     )

#     try:
#         parsed = json.loads(extract_json(response.text))

#         # -------- TOOL REQUIRED --------
#         if "tool" in parsed:
#             tool_name = parsed["tool"]
#             tool_input = parsed["tool_input"]

#             if tool_name not in TOOLS:
#                 raise ValueError(f"Unknown tool: {tool_name}")

#             tool_result = TOOLS[tool_name](tool_input)

#             followup_prompt = f"""
# Tool result: {tool_result}

# Now return ONLY valid JSON:
# {{
#   "result": "final answer as a string",
#   "explanation": "short, clear explanation for the user"
# }}
# """

#             final_response = client.models.generate_content(
#                 model="gemini-2.5-flash",
#                 contents=followup_prompt
#             )

#             final_parsed = json.loads(extract_json(final_response.text))

#             print("\n🤖 Result:", final_parsed["result"])
#             print("ℹ️ Explanation:", final_parsed["explanation"], "\n")

#         # -------- NO TOOL REQUIRED --------
#         else:
#             print("\n🤖 Result:", parsed["result"])
#             print("ℹ️ Explanation:", parsed["explanation"], "\n")

#     except Exception as e:
#         print("\n❌ Agent error:", e, "\n")



from google import genai
import os
from dotenv import load_dotenv
import json
import requests

# ---------------- LOAD ENV ----------------
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
if not API_KEY:
    raise ValueError("GEMINI_API_KEY is not set")

# ---------------- GEMINI CLIENT ----------------
client = genai.Client(api_key=API_KEY)

# ---------------- TOOL ----------------
def get_weather(city: str) -> str:
    url = f"https://wttr.in/{city.lower()}?format=%C+%t"
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            return f"{city}: {response.text.strip()}"
    except Exception:
        pass

    return f"{city}: Weather data not available"

TOOLS = {
    "get_weather": get_weather
}

# ---------------- JSON EXTRACTOR ----------------
def extract_json(text: str) -> str:
    """
    Extracts the first valid JSON object from model output,
    even if wrapped in ```json fences or extra text.
    """
    start = text.find("{")
    end = text.rfind("}")

    if start == -1 or end == -1:
        raise ValueError("No JSON found in model output")

    return text[start:end + 1]

# ---------------- SYSTEM PROMPT ----------------
SYSTEM_PROMPT = """
You are an expert AI assistant.

Solve the user's query correctly.
Think step-by-step internally, but DO NOT reveal your chain of thought.

If a tool is required, return ONLY this JSON:
{
  "tool": "<tool_name>",
  "tool_input": ["city1", "city2"]
}

If no tool is required, return ONLY this JSON:
{
  "result": "final answer as a string",
  "explanation": "short, clear explanation for the user"
}

Available tools:
- get_weather: Takes one city name and returns the weather.
"""

# ---------------- INTERACTIVE LOOP ----------------
print("🤖 Gemini Weather Agent is running. Type 'exit' to quit.\n")

while True:
    user_input = input("> ")

    if user_input.lower() in ["exit", "quit"]:
        print("👋 Goodbye!")
        break

    # -------- FIRST MODEL CALL --------
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=f"{SYSTEM_PROMPT}\nUser input: {user_input}"
    )

    try:
        parsed = json.loads(extract_json(response.text))

        # -------- TOOL REQUIRED --------
        if "tool" in parsed:
            tool_name = parsed["tool"]
            tool_input = parsed["tool_input"]

            if tool_name not in TOOLS:
                raise ValueError(f"Unknown tool: {tool_name}")

            # 🔑 Normalize tool_input to list
            if isinstance(tool_input, str):
                cities = [tool_input]
            elif isinstance(tool_input, list):
                cities = tool_input
            else:
                raise ValueError("tool_input must be string or list")

            # 🔁 Call tool for each city
            tool_results = []
            for city in cities:
                result = TOOLS[tool_name](city)
                tool_results.append(result)

            combined_result = " | ".join(tool_results)

            # -------- SECOND MODEL CALL --------
            followup_prompt = f"""
Tool result:
{combined_result}

Now return ONLY valid JSON:
{{
  "result": "final answer as a string",
  "explanation": "short, clear explanation for the user"
}}
"""

            final_response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=followup_prompt
            )

            final_parsed = json.loads(extract_json(final_response.text))

            print("\n🤖 Result:", final_parsed["result"])
            print("ℹ️ Explanation:", final_parsed["explanation"], "\n")

        # -------- NO TOOL REQUIRED --------
        else:
            print("\n🤖 Result:", parsed["result"])
            print("ℹ️ Explanation:", parsed["explanation"], "\n")

    except Exception as e:
        print("\n❌ Agent error:", e, "\n")
