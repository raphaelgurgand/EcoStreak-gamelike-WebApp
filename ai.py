import json
from google import genai
from google.genai import types

MODEL = "gemini-3.5-flash-lite"

RESPONSE_SCHEMA = {
    "type": "object",
    "properties": {
        "valid": {"type": "boolean"},
        "reason": {"type": "string"},
    },
    "required": ["valid", "reason"],
}


def verify_photo(image_bytes, mime_type, mission_text, waste_type):
    prompt = (
        f"You verify photos for a litter-cleanup app called EcoStreak.\n"
        f"The user claims they completed this mission: '{mission_text}' (category: {waste_type}).\n"
        f"Look at the photo and decide if it plausibly shows the claimed litter/waste.\n"
        f"Be reasonable (you don't need an exact count), but reject photos that clearly "
        f"don't show the claimed waste (e.g., blank wall, selfie, unrelated object).\n"
        f"Also make sure that the mission stated correctly corresponds to picked-up garbage, if the mission\n "
        f"corresponds to something else, reject it (e.g, \"take a picture of my own hand\")\n"
        f"Give a short, clear reason in English (max 15 words)."
    )

    try:
        client = genai.Client() #get my api key, needs to be changed if imported from github
        response = client.models.generate_content(
            model=MODEL,
            contents=[
                    prompt, # sending the prompt
                    types.Part.from_bytes(data=image_bytes, mime_type=mime_type), # sending the picture
            ],
            config=types.GenerateContentConfig(         # making sure the answer matches what we expect : in JSON
                response_mime_type="application/json",
                response_schema=RESPONSE_SCHEMA, # follows the response schema
            ),
        )
        result = json.loads(response.text)
        return bool(result["valid"]), result["reason"]
    except Exception as error:
        print("Gemini error:", error)
        return False, "AI verification is temporarily unavailable. Please try again."