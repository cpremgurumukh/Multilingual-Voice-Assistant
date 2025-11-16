"""
telegram_bot_coqui_whispercpp.py

Telegram bot that uses whisper.cpp for transcription (if available) and Coqui TTS for offline TTS.
It falls back to faster-whisper if whisper.cpp is not configured.
"""

import os
import time
import requests
import subprocess
import json
import uuid
from pathlib import Path

from TTS.api import TTS  # Coqui TTS
from faster_whisper import WhisperModel  # fallback if whisper.cpp not available

# -------- Config ----------
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "<PUT_YOUR_TOKEN_HERE>")
TELEGRAM_API = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}"
TELEGRAM_FILE_API = f"https://api.telegram.org/file/bot{TELEGRAM_BOT_TOKEN}"

BACKEND_CHAT_URL = os.getenv("BACKEND_CHAT_URL", "http://localhost:8000/chat")

TMPDIR = Path("./tmp_telegram")
TMPDIR.mkdir(parents=True, exist_ok=True)

# whisper.cpp settings (optional)
WHISPER_CPP_BIN = os.getenv("WHISPER_CPP_BIN")  # path to whisper.cpp 'main' binary
WHISPER_CPP_MODEL = os.getenv("WHISPER_CPP_MODEL")  # path to whisper.cpp ggml model (e.g., ggml-base.bin)

# Coqui TTS model (change to a multilingual model if you have one)
TTS_MODEL = os.getenv("TTS_MODEL", "tts_models/en/vctk/vits")
tts = TTS(TTS_MODEL)

# Fallback faster-whisper model (CPU/GPU)
FALLBACK_WHISPER_SIZE = os.getenv("FALLBACK_WHISPER_SIZE", "small")  # tiny, base, small, medium, large
whisper_fallback = WhisperModel(FALLBACK_WHISPER_SIZE, device="cpu", compute_type="int8_float32")

def get_updates(offset=None, timeout=30):
    params = {"timeout": timeout}
    if offset:
        params["offset"] = offset
    r = requests.get(f"{TELEGRAM_API}/getUpdates", params=params, timeout=timeout+10)
    r.raise_for_status()
    return r.json()

def send_message(chat_id, text, reply_to=None):
    data = {"chat_id": chat_id, "text": text}
    if reply_to:
        data["reply_to_message_id"] = reply_to
    r = requests.post(f"{TELEGRAM_API}/sendMessage", data=data, timeout=30)
    return r.json()

def send_voice_file(chat_id, ogg_path, reply_to=None):
    files = {"voice": open(ogg_path, "rb")}
    data = {"chat_id": chat_id}
    if reply_to:
        data["reply_to_message_id"] = reply_to
    r = requests.post(f"{TELEGRAM_API}/sendVoice", data=data, files=files, timeout=60)
    return r.json()

def download_file(file_path):
    local = TMPDIR / f"{uuid.uuid4().hex}_{os.path.basename(file_path)}"
    r = requests.get(file_path, stream=True, timeout=60)
    r.raise_for_status()
    with open(local, "wb") as f:
        for chunk in r.iter_content(chunk_size=8192):
            if chunk:
                f.write(chunk)
    return str(local)

def telegram_get_file_path(file_id):
    r = requests.get(f"{TELEGRAM_API}/getFile", params={"file_id": file_id}, timeout=30)
    r.raise_for_status()
    j = r.json()
    if not j.get("ok"):
        raise Exception("getFile failed: " + str(j))
    file_path = j["result"]["file_path"]
    return f"{TELEGRAM_FILE_API}/{file_path}"

def convert_to_wav(input_path, out_wav):
    cmd = ["ffmpeg", "-y", "-i", input_path, "-ar", "16000", "-ac", "1", out_wav]
    subprocess.run(cmd, check=True)

def transcribe_with_whisper_cpp(wav_path, lang_hint=None):
    """
    Try to use whisper.cpp binary if configured. It should output a text file alongside the WAV.
    """
    if not WHISPER_CPP_BIN or not WHISPER_CPP_MODEL:
        return None  # signal fallback
    if not Path(WHISPER_CPP_BIN).exists():
        return None
    # whisper.cpp typical usage: ./main -m model.bin -f file.wav -otxt
    cmd = [WHISPER_CPP_BIN, "-m", WHISPER_CPP_MODEL, "-f", wav_path, "-otxt"]
    if lang_hint:
        # whisper.cpp may accept -l for language depending on build; include if available
        cmd += ["-l", lang_hint.split("-")[0]]
    try:
        subprocess.run(cmd, check=True, timeout=120)
        txt_path = wav_path + ".txt"
        if Path(txt_path).exists():
            return Path(txt_path).read_text(encoding="utf-8").strip()
        return None
    except Exception as e:
        print("whisper.cpp failed:", e)
        return None

def transcribe_with_fallback_whisper(wav_path, lang_hint=None):
    try:
        # faster-whisper returns generator of segments; we join texts
        segments, info = whisper_fallback.transcribe(wav_path, language=lang_hint.split("-")[0] if lang_hint else None)
        texts = [seg.text for seg in segments]
        return " ".join(texts).strip()
    except Exception as e:
        print("faster-whisper failed:", e)
        return ""

def transcribe_audio(wav_path, lang_hint=None):
    # Try whisper.cpp first
    text = transcribe_with_whisper_cpp(wav_path, lang_hint=lang_hint)
    if text is not None:
        return text
    # fallback
    return transcribe_with_fallback_whisper(wav_path, lang_hint=lang_hint)

def synthesize_with_coqui(reply_text, lang_code="en"):
    # Use Coqui TTS to synthesize to WAV, then convert to OGG/Opus for Telegram voice
    out_wav = str(TMPDIR / f"{uuid.uuid4().hex}.wav")
    # TTS.tts_to_file supports file path; choose voice model appropriate for language
    tts.tts_to_file(text=reply_text, file_path=out_wav)
    # convert wav to ogg opus
    out_ogg = str(TMPDIR / f"{uuid.uuid4().hex}.ogg")
    cmd = ["ffmpeg", "-y", "-i", out_wav, "-c:a", "libopus", "-b:a", "64k", out_ogg]
    subprocess.run(cmd, check=True)
    try:
        os.remove(out_wav)
    except Exception:
        pass
    return out_ogg

def forward_to_backend(text, lang_code="en-US", model="llama3"):
    payload = {"text": text, "language": lang_code, "model": model}
    r = requests.post(BACKEND_CHAT_URL, json=payload, timeout=60)
    r.raise_for_status()
    return r.json()

def run_polling():
    print("Starting Telegram polling loop. Press Ctrl+C to stop.")
    last_update_id = None
    while True:
        try:
            updates = get_updates(offset=last_update_id, timeout=30)
            for item in updates.get("result", []):
                last_update_id = item["update_id"] + 1
                msg = item.get("message") or item.get("edited_message")
                if not msg:
                    continue
                chat_id = msg["chat"]["id"]
                message_id = msg["message_id"]
                if "text" in msg:
                    user_text = msg["text"]
                    print(f"Text from {chat_id}: {user_text}")
                    try:
                        backend_resp = forward_to_backend(user_text, lang_code="en-US", model="llama3")
                        reply_text = backend_resp.get("reply", "[no reply]")
                        send_message(chat_id, reply_text, reply_to=message_id)
                        ogg = synthesize_with_coqui(reply_text, lang_code="en")
                        send_voice_file(chat_id, ogg, reply_to=message_id)
                        os.remove(ogg)
                    except Exception as e:
                        print("Error handling text:", e)
                        send_message(chat_id, f"Error processing your message: {e}", reply_to=message_id)

                elif "voice" in msg or "audio" in msg or "document" in msg:
                    media = msg.get("voice") or msg.get("audio") or msg.get("document")
                    file_id = media["file_id"]
                    print(f"Voice from {chat_id}, file_id: {file_id}")
                    try:
                        file_url = telegram_get_file_path(file_id)
                        dl_path = download_file(file_url)
                        wav_path = str(TMPDIR / f"{uuid.uuid4().hex}.wav")
                        convert_to_wav(dl_path, wav_path)
                        lang_hint = None
                        if "caption" in msg and msg["caption"]:
                            if any("\u0900" <= c <= "\u097F" for c in msg["caption"]):
                                lang_hint = "hi"
                        text = transcribe_audio(wav_path, lang_hint=lang_hint)
                        print("Transcribed text:", text)
                        if not text:
                            send_message(chat_id, "Could not transcribe audio.", reply_to=message_id)
                        else:
                            lang_code = "en-US"
                            if any("\u0900" <= c <= "\u097F" for c in text):
                                lang_code = "hi-IN"
                            backend_resp = forward_to_backend(text, lang_code=lang_code, model="llama3")
                            reply_text = backend_resp.get("reply", "[no reply]")
                            send_message(chat_id, reply_text, reply_to=message_id)
                            tts_lang = "hi" if lang_code.startswith("hi") else "en"
                            ogg = synthesize_with_coqui(reply_text, lang_code=tts_lang)
                            send_voice_file(chat_id, ogg, reply_to=message_id)
                            os.remove(ogg)
                        try:
                            os.remove(dl_path)
                            os.remove(wav_path)
                        except Exception:
                            pass
                    except Exception as e:
                        print("Error handling voice:", e)
                        send_message(chat_id, f"Error processing voice message: {e}", reply_to=message_id)
                else:
                    send_message(chat_id, "I can handle text and voice messages. Send a text or a voice note.", reply_to=message_id)

        except KeyboardInterrupt:
            print("Stopping polling.")
            break
        except Exception as e:
            print("Polling loop error:", e)
            time.sleep(5)


if __name__ == "__main__":
    if TELEGRAM_BOT_TOKEN.startswith("<PUT"):
        print("Please set TELEGRAM_BOT_TOKEN environment variable or edit the script with your token.")
        exit(1)
    run_polling()
