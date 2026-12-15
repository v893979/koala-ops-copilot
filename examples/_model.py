"""Shared helper: one Gemini call that returns JSON.

Every example takes a ``model`` function so the tests can pass a fake.
The real one reads the model ID from OPS_MODEL (see Appendix A).
"""

import json
import os


def gemini_json(prompt: str) -> dict:
    from google import genai
    from google.genai import types

    client = genai.Client()  # reads the GOOGLE_* environment settings
    response = client.models.generate_content(
        model=os.environ["OPS_MODEL"],
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json", temperature=0),
    )
    return json.loads(response.text)
