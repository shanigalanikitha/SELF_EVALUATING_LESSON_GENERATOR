import os
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

MODEL_NAME = "openai/gpt-oss-20b"

MAX_RETRIES = 2

TARGET_AUDIENCE = (
    "A 12th-grade graduate from India with limited English vocabulary, "
    "from a non-English-medium background, starting an AI career."
)

DEFAULT_TOPIC = "Introduction to RAG"