from pydantic import BaseModel, Field, ConfigDict

class ImageGenerationRequest(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    prompt: str = Field(min_length=3, max_length=500)
    width: int = Field(default=512, ge=256, le=512, multiple_of=8)
    height: int = Field(default=512, ge=256, le=512, multiple_of=8)
    steps: int = Field(default=2, ge=1, le=4)