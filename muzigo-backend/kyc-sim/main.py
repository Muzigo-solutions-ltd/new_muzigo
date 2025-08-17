from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="kyc-sim")

class FaceMatchReq(BaseModel):
    selfie_url: str | None = None
    id_url: str | None = None

@app.post("/face-match")
def face_match(body: FaceMatchReq):
    # Deterministic score: simple hash of inputs length
    score = 0.9 if (body.selfie_url and body.id_url) else 0.3
    return {"score": score} 