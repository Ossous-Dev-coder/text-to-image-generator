from Schemas.schemas import ImageGenerationRequest
from io import BytesIO

class ImageGenerationService:
    def __init__(self, pipeline):
        self.pipeline = pipeline

    def generate(self, request: ImageGenerationRequest):
        image = self.pipeline(
            prompt=request.prompt,
            width=request.width,
            heigth=request.height,
            num_interface_steps=request.steps,
            guidance_scale=0.0
        ).images[0]

        buffer = BytesIO()
        image.save(buffer, format="PNG")

        return buffer.getvalue()