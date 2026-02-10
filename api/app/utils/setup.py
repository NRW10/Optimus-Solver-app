import openai
import firebase_admin
from firebase_admin import credentials, firestore
import json
import base64


def get_clients(config):
    llm_model = config.get("LLM_MODEL", "llama-3.3-70b-versatile")

    groq_api_key = config.get("GROQ_API_KEY")
    openai_api_key = config.get("OPENAI_API_KEY")

    if groq_api_key:
        llm_client = openai.OpenAI(
            api_key=groq_api_key,
            base_url="https://api.groq.com/openai/v1",
        )
    elif openai_api_key:
        llm_client = openai.OpenAI(api_key=openai_api_key)
    else:
        raise ValueError("Neither GROQ_API_KEY nor OPENAI_API_KEY is set")

    # Decode Firebase credentials from environment variable
    firebase_creds_json = base64.b64decode(config["FIREBASE_CREDENTIALS"]).decode(
        "utf-8"
    )
    firebase_creds = json.loads(firebase_creds_json)

    cred = credentials.Certificate(firebase_creds)

    firebase_admin.initialize_app(cred)

    db = firestore.client()

    return {
        "llm_client": llm_client,
        "llm_model": llm_model,
        "firestore_client": db,
    }
