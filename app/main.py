import os
from fastapi import FastAPI
from pydantic import BaseModel
from openai import OpenAI

client = OpenAI(base_url=os.environ["OPENAI_BASE_URL"], api_key=os.environ["OPENAI_API_KEY"])
MODEL = os.environ.get("MODEL", "qwen3.8-27b")
app = FastAPI()

class Req(BaseModel):
    text: str

@app.get("/healthz")
def healthz():
    return {"ok": True}

@app.post("/summarize")
def summarize(req: Req):
    r = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "system", "content": "Summarize in 3 bullet points."},
                  {"role": "user", "content": req.text}],
        max_tokens=300,
    )
    return {"summary": r.choices[0].message.content}
