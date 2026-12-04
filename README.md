# LLM Gateway API

A small FastAPI service that sits in front of an LLM provider. It validates
requests, keeps the API key on the server, and turns provider failures into
clear HTTP errors.

## Features
- `GET /health` for a simple liveness check
- `POST /chat` sends a message to an LLM and returns the reply and the model name
- Optional `system_prompt` and `temperature` (0 to 2)
- Input validation with Pydantic
- Timeout and error handling (see the table below)
- Works with any OpenAI-compatible provider (tested with Gemini); change the settings in `.env`

## Setup
```bash
git clone https://github.com/sdkharade12/llm-gateway-api.git
cd llm-gateway-api
uv sync
copy .env.example .env      # on macOS/Linux: cp .env.example .env
```
Then open `.env` and put in your own API key.

## Run
```bash
uv run python -m uvicorn main:app --reload
```
Interactive docs: http://127.0.0.1:8000/docs

## Example
Request:
```bash
curl -X POST http://127.0.0.1:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What is FastAPI?", "temperature": 0.2}'
```
Response:
```json
{ "reply": "[paste a real reply here]", "model": "gemini-3.5-flash-lite" }
```

## Error codes
| Status | Meaning |
|---|---|
| 422 | Invalid input (empty message, temperature outside 0 to 2, and so on) |
| 429 | Provider rate limit reached |
| 500 | Server config missing (API key or model not set) |
| 502 | Provider unreachable or returned an error |
| 504 | Provider took longer than `LLM_TIMEOUT` seconds |

## Tests
```bash
uv run python -m pytest -v
```
The chat test uses a mocked LLM call, so it needs no API key or internet.

## What I learned
## What I learned
- A gateway should turn every kind of failure into a specific HTTP status
  (422 bad input, 500 config, 502 provider error, 504 timeout, 429 rate limit)
  so callers know what went wrong.
- The timeout sets the maximum time to wait for the provider. If it passes,
  the library raises an error and the API returns 504 instead of hanging.
- The LLM call lives in its own function so tests can replace it with a mock.
  That keeps tests fast, free and repeatable, and separates HTTP handling
  from LLM logic.
- The system prompt sets the model's role and style, while temperature controls
  how random the answers are.