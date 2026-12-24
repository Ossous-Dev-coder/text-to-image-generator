from unittest.mock import MagicMock
from Services.image_generation_service import ImageGenerationService
from Schemas.schemas import ImageGenerationRequest

def test_image_generation():

    mock_pipline = MagicMock()

    service = ImageGenerationService(pipeline=mock_pipline)
    request = ImageGenerationRequest(prompt="A red new car")

    service.generate(request=request)

    mock_pipline.assert_called_once_with(
        prompt=request.prompt,
        width=512,
        height=512,
        num_inference_steps=2,
        guidance_scale=0.0
    )

