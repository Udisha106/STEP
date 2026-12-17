"""The only file that talks to Gemini."""
import json

from google import genai
from google.genai import errors, types

from . import config


class AIError(Exception):
    def __init__(self, status, message):
        super().__init__(message)
        self.status = status
        self.message = message


def ask_json(prompt, image=None, image_type=None):
    if not config.GEMINI_API_KEY:
        raise AIError(502, "No API key is set on the server.")
    contents = [prompt]
    if image:
        contents.append(types.Part.from_bytes(data=image, mime_type=image_type))
    try:
        client = genai.Client(api_key=config.GEMINI_API_KEY)
        reply = client.models.generate_content(
            model=config.GEMINI_MODEL,
            contents=contents,
            config=types.GenerateContentConfig(response_mime_type="application/json"),
        )
        result = json.loads(reply.text)
        if not isinstance(result, dict):
            raise ValueError("not a JSON object")
        return result
    except errors.APIError as error:
        print("Gemini error:", error)
        if error.code == 429:
            raise AIError(429, "The free limit is reached. Please wait a minute and try again.")
        raise AIError(502, "The AI service failed. Please try again.")
    except Exception as error:
        print("AI reply problem:", error)
        raise AIError(502, "The AI service failed. Please try again.")
