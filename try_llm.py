import os

from dotenv import load_dotenv
from openai import OpenAI

# Parse a .env file and then load all the variables found as environment variables.
load_dotenv()

client = OpenAI(
    api_key=os.getenv("LLM_API_KEY"),
    base_url=os.getenv("LLM_BASE_URL")
)

response = client.chat.completions.create(
    model = os.getenv("LLM_MODEL", "gemini-3.5-flash-lite"),
    messages = [{"role": "user", "content": "Say hello in one sentence."}]
)
print(response.choices[0].message.content)