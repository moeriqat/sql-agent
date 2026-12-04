from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.agent import query

app = FastAPI(title="SQL Agent")


class AskRequest(BaseModel):
    question: str


@app.post("/ask")
def ask_endpoint(req: AskRequest):
    try:
        result = query(req.question)
    except ValueError as e:
        raise HTTPException(status_code=502, detail=str(e))
    if result["error"]:
        raise HTTPException(status_code=422, detail=result)
    return result
