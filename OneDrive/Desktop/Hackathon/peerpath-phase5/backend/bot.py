"""Telegram channel: text, photo or voice note in; short text and voice note out."""
import io
import sys
import time
from datetime import datetime

import httpx
from gtts import gTTS

from app import config, engine, llm

API = "https://api.telegram.org"
LOG = config.ROOT / "data" / "bot_log.csv"
HELP = ("Send a question, a photo of a textbook page, or a voice note.\n"
        "Language: /en English, /hi हिन्दी, /ta தமிழ், /te తెలుగు\n"
        "Send 'simpler' to hear the last answer in easier words.")
chats = {}


def call(method, files=None, **data):
    reply = httpx.post(f"{API}/bot{config.TELEGRAM_BOT_TOKEN}/{method}", data=data, files=files, timeout=70).json()
    if not reply.get("ok"):
        raise RuntimeError(reply.get("description", "Telegram error"))
    return reply["result"]


def download(file_id):
    path = call("getFile", file_id=file_id)["file_path"]
    reply = httpx.get(f"{API}/file/bot{config.TELEGRAM_BOT_TOKEN}/{path}", timeout=70)
    reply.raise_for_status()
    return reply.content


def speech(text, language):
    audio = io.BytesIO()
    gTTS(text, lang=language).write_to_fp(audio)
    return audio.getvalue()


def read_request(message):
    """Turn a Telegram message into the engine's input."""
    if message.get("voice"):
        voice = message["voice"]
        if voice.get("duration", 0) > 60:
            raise llm.AIError(400, "Please send a voice note shorter than one minute.")
        return {"text": "Answer the question in the voice note.", "image": download(voice["file_id"]),
                "image_type": "audio/ogg"}
    if message.get("photo"):
        return {"text": message.get("caption", ""), "image": download(message["photo"][-1]["file_id"]),
                "image_type": "image/jpeg"}
    if message.get("text"):
        return {"text": message["text"][:2000]}
    raise llm.AIError(400, HELP)


def handle(message):
    chat_id = message["chat"]["id"]
    chat = chats.setdefault(chat_id, {"language": "en", "last": None})
    text = message.get("text", "").strip()
    command = text.lower().lstrip("/")
    if text.startswith("/"):
        if command in engine.LANGUAGES:
            chat["language"] = command
            return call("sendMessage", chat_id=chat_id, text=f"Language set to {engine.LANGUAGES[command]}.")
        return call("sendMessage", chat_id=chat_id, text=HELP)

    started, ok = time.time(), False
    try:
        level = "normal"
        if command == "simpler" and chat["last"]:
            request, level = chat["last"], "simpler"
        else:
            request = read_request(message)
        call("sendChatAction", chat_id=chat_id, action="record_voice")
        result = engine.explain(chat["language"], level, **request)
        chat["last"] = request
        source = "".join(f"\n\nFrom the textbook: {line}" for line in result["source_lines"][:1])
        call("sendMessage", chat_id=chat_id, text=result["answer"] + source)
        try:
            call("sendVoice", chat_id=chat_id,
                 files={"voice": ("answer.mp3", speech(result["answer"], chat["language"]), "audio/mpeg")})
        except Exception as error:
            print("Voice failed:", type(error).__name__)
            call("sendMessage", chat_id=chat_id, text="I could not make the audio this time.")
        ok = True
    except llm.AIError as error:
        call("sendMessage", chat_id=chat_id, text=error.message)
    finally:
        with LOG.open("a", encoding="utf-8") as log:
            log.write(f"{datetime.now().isoformat()},{time.time() - started:.1f},{int(ok)}\n")


def main():
    if not config.TELEGRAM_BOT_TOKEN:
        sys.exit("Add TELEGRAM_BOT_TOKEN to your .env file first.")
    print("Bot is running. Press Ctrl+C to stop.")
    offset = 0
    while True:
        try:
            for update in call("getUpdates", offset=offset, timeout=50):
                offset = update["update_id"] + 1
                if "message" in update:
                    handle(update["message"])
        except KeyboardInterrupt:
            break
        except Exception as error:
            # Only the error type: full messages can contain the secret token.
            print("Problem:", str(error) if isinstance(error, RuntimeError) else type(error).__name__)
            time.sleep(5)


if __name__ == "__main__":
    main()
