import pytest
from PIL import Image
from io import BytesIO
from unittest.mock import MagicMock
from Services.image_generation_service import ImageGenerationService
from Schemas.schemas import ImageGenerationRequest

def test_pipeline_calls():

    mock_pipeline = MagicMock()

    service = ImageGenerationService(pipeline=mock_pipeline)
    request = ImageGenerationRequest(prompt="A red new car")

    service.generate(request=request)

    mock_pipeline.assert_called_once_with(
        prompt=request.prompt,
        width=512,
        height=512,
        num_inference_steps=2,
        guidance_scale=0.0
    )

def test_output_image_type():

    mock_pipeline= MagicMock()

    fake_image = Image.new("RGB", (512, 512))
    mock_pipeline.return_value.images = [fake_image]

    request = ImageGenerationRequest(prompt="a white cat")
    service = ImageGenerationService(mock_pipeline)
    result = service.generate(request=request)

    assert isinstance(result, bytes)
    with Image.open(BytesIO(result)) as image:
        image.load()
        assert image.format == "PNG"
        assert image.size == (512, 512)

def test_generate_propagates_pipeline_error():

    mock_pipeline = MagicMock()
    mock_pipeline.side_effect = RuntimeError("Model failed")

    request = ImageGenerationRequest(prompt="a white cat")
    service = ImageGenerationService(mock_pipeline)


    with pytest.raises(expected_exception=RuntimeError, match="Model failed"): 
        service.generate(request=request)