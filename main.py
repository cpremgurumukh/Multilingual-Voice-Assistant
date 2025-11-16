"""main.py - FastAPI backend for the voice assistant with static file serving.

Usage:
  1) Ensure Ollama is running: `ollama serve`
  2) Activate venv and install requirements
  3) Run: `uvicorn main:app --reload --port 8000`
  4) Open http://127.0.0.1:8000/ in your browser or use the Telegram bot.
"""

import re
import json
import os
import requests
from datetime import datetime
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional

# -------- CONFIG ----------
OLLAMA_BASE = os.getenv("OLLAMA_BASE", "http://localhost:11434")
OLLAMA_CHAT_ENDPOINT = OLLAMA_BASE.rstrip("/") + "/api/chat"
DEFAULT_MODEL = os.getenv("OLLAMA_MODEL", "llama3")
MEMORY_FILE = "memory_store.json"

# -------- FASTAPI ----------
app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # demo simplicity
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files (serve index.html and assets from project root)
app.mount("/static", StaticFiles(directory="."), name="static")

# root -> serve index.html
@app.get("/", include_in_schema=False)
def root():
    index_path = "index.html"
    if os.path.exists(index_path):
        return FileResponse(index_path, media_type="text/html")
    return RedirectResponse(url="/docs")

# -------- REQUEST MODEL ----------
class ChatRequest(BaseModel):
    text: str
    language: str = "en-US"
    model: Optional[str] = None

# -------- MEMORY HELPERS ----------
def load_memory():
    if not os.path.exists(MEMORY_FILE):
        return {}
    try:
        with open(MEMORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}

def save_memory(mem):
    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(mem, f, ensure_ascii=False, indent=2)

# -------- TOOLS (SLM-like deterministic functions) ----------
def tool_get_time(args):
    now = datetime.now()
    tz = args.get("tz") if isinstance(args, dict) else None
    if tz:
        return f"Local time: {now.strftime('%Y-%m-%d %H:%M:%S')} (tz requested: {tz})"
    return now.strftime("%Y-%m-%d %H:%M:%S")

def tool_remember(args):
    if not isinstance(args, dict):
        return "remember needs args object"
    key = args.get("key")
    value = args.get("value")
    if not key or value is None:
        return "remember requires 'key' and 'value'"
    mem = load_memory()
    mem[key] = value
    save_memory(mem)
    return f"Saved {key}."

def tool_recall(args):
    if not isinstance(args, dict):
        return "recall needs args object"
    key = args.get("key")
    if not key:
        return "recall requires 'key'"
    mem = load_memory()
    return mem.get(key, f"No memory for key '{key}'")

TOOL_MAP = {
    "get_time": tool_get_time,
    "remember": tool_remember,
    "recall": tool_recall,
}

# -------- SYSTEM PROMPT (few-shot + instructions) ----------
SYSTEM_PROMPT_TEMPLATE = """
You are a concise, helpful multilingual assistant used for a student project.
User language: {lang_name} (code: {lang_code}).
Rules (CRITICAL):
1) Always respond in the user's language only. Do not switch languages.
2) If you need the backend to run a tool (get_time, remember, recall), YOU MUST reply with ONLY a single JSON object (no other text) exactly like:
   {{"tool":"<tool_name>","args":{{ ... }}}}
   Example: {{"tool":"get_time","args":{{}}}}
   Example: {{"tool":"remember","args":{{"key":"fav_color","value":"blue"}}}}
   Example: {{"tool":"recall","args":{{"key":"fav_color"}}}}
3) If you do NOT need a tool, reply with a short natural sentence in the user's language.
4) DO NOT include any extra commentary when emitting JSON.
Few-shot examples:
User: "What time is it?"
Assistant: {{"tool":"get_time","args":{{}}}}
----
User: "Remember my favorite color is blue"
Assistant: {{"tool":"remember","args":{{"key":"fav_color","value":"blue"}}}}
----
User: "What's my favorite color?"
Assistant: {{"tool":"recall","args":{{"key":"fav_color"}}}}
----
Now: respond to the user's input.
"""

def build_system_prompt(lang_code: str):
    lang_name = "English"
    if lang_code.startswith("hi"):
        lang_name = "Hindi"
    elif lang_code.startswith("te"):
        lang_name = "Telugu"
    elif lang_code.startswith("ta"):
        lang_name = "Tamil"
    return SYSTEM_PROMPT_TEMPLATE.format(lang_name=lang_name, lang_code=lang_code)

# -------- LLM CALL ----------
def call_ollama_chat(model: str, messages: list, timeout: int = 60):
    payload = {"model": model, "messages": messages}
    try:
        r = requests.post(OLLAMA_CHAT_ENDPOINT, json=payload, timeout=timeout)
        r.raise_for_status()
        data = r.json()
        # possible shapes
        if isinstance(data, dict):
            if "message" in data and isinstance(data["message"], dict):
                return data["message"].get("content", "")
            if "choices" in data and isinstance(data["choices"], list):
                try:
                    return data["choices"][0]["message"]["content"]
                except Exception:
                    return str(data)
        return str(data)
    except Exception as e:
        return f"[Error calling Ollama: {e}]"

# -------- JSON extraction helper ----------
JSON_RE = re.compile(r"\{.*\}", re.DOTALL)
def extract_json(text):
    m = JSON_RE.search(text)
    if not m:
        return None
    cand = m.group(0)
    try:
        return json.loads(cand)
    except Exception:
        try:
            return json.loads(cand.replace("'", '"'))
        except Exception:
            return None

# -------- MAIN ENDPOINT ----------
from fastapi import HTTPException

@app.post("/chat")
def chat(req: ChatRequest):
    model = req.model or DEFAULT_MODEL
    user_text = req.text.strip()
    lang_code = req.language or "en-US"
    if not user_text:
        raise HTTPException(status_code=400, detail="No text provided.")

    system_prompt = build_system_prompt(lang_code)
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_text}
    ]

    initial_reply = call_ollama_chat(model=model, messages=messages)
    parsed = extract_json(initial_reply)

    if parsed and isinstance(parsed, dict) and parsed.get("tool"):
        tool_name = parsed.get("tool")
        args = parsed.get("args", {}) if isinstance(parsed.get("args", {}), dict) else {}
        func = TOOL_MAP.get(tool_name)
        if not func:
            tool_result = f"Unknown tool: {tool_name}"
        else:
            try:
                tool_result = func(args)
            except Exception as e:
                tool_result = f"[tool error] {e}"

        # Provide the tool result back to the model to generate final reply
        followup = [
            {"role":"system", "content": system_prompt},
            {"role":"user", "content": user_text},
            {"role":"assistant", "content": json.dumps(parsed)},
            {"role":"assistant", "content": f"TOOL_RESULT: {tool_result}"},
            {"role":"user", "content": "Please produce the final reply to the user using the tool result above. Keep it short."}
        ]
        final = call_ollama_chat(model=model, messages=followup)
        # if final contains JSON still, fallback to tool_result presentation
        if extract_json(final):
            final = str(tool_result)
        return {"reply": final, "tool_used": tool_name, "tool_result": tool_result}

    # otherwise no tool request
    return {"reply": initial_reply}
