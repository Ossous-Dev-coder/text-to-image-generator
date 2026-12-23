from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, Response, HTTPException
from diffusers.pipelines.auto_pipeline import AutoPipelineForText2Image
from Schemas.schemas import ImageGenerationRequest
import torch
from Services.image_generation_service import ImageGenerationService
from threading import Lock



@asynccontextmanager
async def lifespan(app: FastAPI):

    print("Loading model...")

    app.state.pipeline = AutoPipelineForText2Image.from_pretrained(
        "stabilityai/sd-turbo",
        torch_dtype=torch.bfloat16,
        variant="fp16",
        use_safetensors=True,
        low_cpu_mem_usage=True
    ).to("cpu")

    print("Model loaded successfully")

    app.state.generation_lock = Lock()
    app.state.image_service = ImageGenerationService(app.state.pipeline)

    yield

    del app.state.image_service
    del app.state.pipeline
    print("Model unloaded")


app = FastAPI(lifespan=lifespan)


@app.get("/health", status_code=200)
def health_check():
    return {
        "status": "healthy"
    }

@app.post("/images/generate")
def generate(body: ImageGenerationRequest, request: Request):

    service = request.app.state.image_service
    lock = request.app.state.generation_lock

    if not lock.acquire(blocking=False):
        raise HTTPException(status_code=503, detail="Image generation is busy. Try again later.")

    try:
        image_bytes = service.generate(body)

        return Response(
            content=image_bytes,
            media_type="image/png"
        )
    finally:
        lock.release()