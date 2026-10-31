from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

from config import CHAT_MODEL

def call_llm(system, user ):
    resp = OpenAI().chat.completions.create(
        model=CHAT_MODEL,
        temperature=0,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user}
        ]
    )
    return resp.choices[0].message.content
