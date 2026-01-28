# from openai import OpenAI
# from dotenv import load_dotenv

# load_dotenv()

# client = OpenAI()


# def main():
#     user_query = input("> ")
#     response = client.chat.completions.create(model="gpt-4o", messages=[{"role": "user", "content": user_query}])

#     print(f"🤖: { response.choices[0].message.content}")

# main()



import google.generativeai as genai
from dotenv import load_dotenv
import os
import requests

load_dotenv()

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

model = genai.GenerativeModel("gemini-1.5-flash")

def get_weather(city: str):
    url = f"https://wttr.in/{city.lower()}?format=%C+%t"
    response = requests.get(url)

    if response.status_code == 200:
        return f"the weather in {city} is {response.text}"
    return f"could not find weather for {city}"

def main():
    user_query = input("> ")

    response = model.generate_content(user_query)

    print(f"🤖: {response.text}")

print(get_weather("kolkata"))


