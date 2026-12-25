import torch
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, Response, HTTPException
from diffusers.pipelines.auto_pipeline import AutoPipelineForText2Image
from Schemas.schemas import ImageGenerationRequest
from Services.image_generation_service import ImageGenerationService
from threading import Lock

logging.basicConfig(level=logging.INFO)

logger = logging.getLogger(__name__)



@asynccontextmanager
async def lifespan(app: FastAPI):

    logger.info("Loading model...")

    app.state.pipeline = AutoPipelineForText2Image.from_pretrained(
        "stabilityai/sd-turbo",
        torch_dtype=torch.bfloat16,
        variant="fp16",
        use_safetensors=True,
        low_cpu_mem_usage=True
    ).to("cpu")

    logger.info("Model loaded successfully")

    app.state.generation_lock = Lock()
    app.state.image_service = ImageGenerationService(app.state.pipeline)

    yield

    del app.state.image_service
    del app.state.pipeline
    logger.info("Model unloaded")


app = FastAPI(lifespan=lifespan)


@app.get("/health/live")
def liveness():
    return {
        "status": "healthy"
    }

@app.get("/health/ready")
def readiness(request: Request):
    service = getattr(request.app.state, "image_service", None)

    if service is None:
        raise HTTPException(status_code=503, detail="Image generation service is unavailable")

    return {"status": "ready"}


@app.post("/images/generate")
def generate(body: ImageGenerationRequest, request: Request):

    service = getattr(request.app.state, "image_service", None)

    if service is None:
        raise HTTPException(status_code=503, detail="Image generation service is unavailable")
    
    lock = request.app.state.generation_lock

    if not lock.acquire(blocking=False):
        raise HTTPException(status_code=503, detail="Image generation is busy. Try again later.")

    try:
        logger.info("Image generation started")

        image_bytes = service.generate(body)

        logger.info("Image generation completed")

        return Response(
            content=image_bytes,
            media_type="image/png"
        )
    except Exception:
        logger.exception("Image generation failed")
        raise HTTPException(status_code=500, detail="Failed to generate image")

    finally:
        lock.release()