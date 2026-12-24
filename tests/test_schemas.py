import pytest
from Schemas.schemas import ImageGenerationRequest
from pydantic import ValidationError


def test_default_image_dimensions():

    prompt="A white cate setting on a table"
    request= ImageGenerationRequest(prompt=prompt)

    assert request.height == 512
    assert request.width == 512

def test_default_image_inference_steps():

    prompt="A white cate setting on a table"
    request= ImageGenerationRequest(prompt=prompt)

    assert request.steps == 2

@pytest.mark.parametrize("width", [128, 257, 520, 1000])
def test_invalid_width(width):

    prompt="A white cate setting on a table"

    with pytest.raises(ValidationError):
        ImageGenerationRequest(prompt=prompt, width=width)

@pytest.mark.parametrize("height", [128, 257, 513, 1024])
def test_invalid_height(height):

    prompt="A white cate setting on a table"

    with pytest.raises(ValidationError):
        ImageGenerationRequest(prompt=prompt, height=height)

@pytest.mark.parametrize("height, width", [(256, 256), (320, 320), (384, 384), (448, 448), (512, 512), (256, 512), (512, 256)])
def test_valid_dimensions(height, width):

    prompt="A white cate setting on a table"
    request = ImageGenerationRequest(prompt=prompt, width=width, height=height)

    assert request.width == width
    assert request.height == height

@pytest.mark.parametrize("prompt", ["", "  ", "a", "ab"])
def test_invalid_prompt(prompt):

    with pytest.raises(ValidationError):
        ImageGenerationRequest(prompt=prompt)

@pytest.mark.parametrize("steps", [-1, 0, 5, 10])
def test_invalid_steps(steps):

    prompt="A white cate setting on a table"
    with pytest.raises(ValidationError):
        ImageGenerationRequest(prompt=prompt, steps=steps)

