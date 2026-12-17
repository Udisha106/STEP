"""Run this once to confirm your free Gemini key works."""
import sys

from google import genai

from app import config

if not config.GEMINI_API_KEY:
    sys.exit("No key found. Copy .env.example to .env and paste your key after GEMINI_API_KEY=")

try:
    client = genai.Client(api_key=config.GEMINI_API_KEY)
    reply = client.models.generate_content(
        model=config.GEMINI_MODEL,
        contents="In one short Hindi sentence, say what photosynthesis is. Keep the word photosynthesis in English.",
    )
except Exception as error:
    sys.exit(f"The request failed: {error}")

print("Key works. The model replied:")
print(reply.text)
