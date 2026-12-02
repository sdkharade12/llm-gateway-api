import os
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from openai import OpenAI, APITimeoutError, APIConnectionError, APIStatusError

load_dotenv()

app = FastAPI(title="LLM Gateway API")

class ChatRequest(BaseModel):
    message: str = Field(..., min_length = 1, max_length = 200)
    system_prompt: str | None = Field(default = None, max_length=500)
    temperature: float = Field(default=0.7, ge=0, le=2)

class ChatResponse(BaseModel):
    reply: str
    model: str

def call_llm(message: str, system_prompt: str | None = None, temperature = 0.7) -> str:
    api_key = os.getenv("LLM_API_KEY")
    model = os.getenv("LLM_MODEL")
    if not api_key or not model:
        raise HTTPException(status_code=500, detail="Server error, key or config is missing")

    client = OpenAI(
        api_key=api_key,
        base_url=os.getenv("LLM_BASE_URL"),
        timeout=float(os.getenv("LLM_TIMEOUT", 20)),
        max_retries=0 # fail fast, so the timeout means what it says
    )

    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": message})

    response = client.chat.completions.create(model=model, messages=messages, temperature=temperature)
    return response.choices[0].message.content or ""

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    try:
        reply = call_llm(req.message, req.system_prompt, req.temperature)
    except APITimeoutError:
        raise HTTPException(status_code=504, detail="LLM request timed out")
    except APIConnectionError:
        raise HTTPException(status_code=502, detail="Could not reach the LLM Provider")
    except APIStatusError as e:
        if e.status_code == 429:
            raise HTTPException(status_code=429, detail="Rate Limit hit, try again later")
        raise HTTPException(status_code=502, detail=f"LLM Provider error ({e.status_code})")

    return ChatResponse(reply=reply, model=os.getenv("LLM_MODEL", "unknown"))