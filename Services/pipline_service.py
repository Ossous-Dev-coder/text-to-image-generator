import torch
from diffusers.pipelines.auto_pipeline import AutoPipelineForText2Image




def load_pipline():
            
    pipeline = AutoPipelineForText2Image.from_pretrained(
                    "stabilityai/sd-turbo",
                    torch_dtype=torch.bfloat16,
                    variant="fp16",
                    use_safetensors=True,
                    low_cpu_mem_usage=True
                    ).to("cpu")
    return pipeline    