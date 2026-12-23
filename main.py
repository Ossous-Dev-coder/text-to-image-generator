from fastapi import FastAPI
from schemas import ImageGenerationRequest

app = FastAPI()

@app.get("/health", status_code=200)
def health_check():
    return {
        "status": "healthy"
    }

@app.post("/images/generate")
def generate(request: ImageGenerationRequest):
    return request