# text-to-image-generator

Generate a PNG from a text prompt with a local FastAPI server. The API runs [SD-Turbo](https://huggingface.co/stabilityai/sd-turbo) on the CPU using PyTorch and Hugging Face Diffusers. No GPU is required.

## Run locally

Clone the repository and create a Python virtual environment.

```sh
git clone https://github.com/Ossous-Dev-coder/images-generator.git
cd images-generator
python -m venv .venv
```

Activate the environment with `source .venv/bin/activate` on Linux or macOS, or `.\.venv\Scripts\Activate.ps1` in Windows PowerShell.

Install PyTorch separately because it is missing from `requirements.txt`. Then install the remaining dependencies and start the server.

```sh
python -m pip install torch
python -m pip install -r requirements.txt
python -m uvicorn main:app --workers 1
```

The first launch downloads the model from Hugging Face and caches it locally. Wait for Uvicorn to report that startup is complete, then open [Swagger UI](http://127.0.0.1:8000/docs) to try the API.

## Generate an image

Run this command in a second terminal using Bash. It saves the response as `marrakech.png` in the current directory.

```bash
curl --fail --show-error http://127.0.0.1:8000/images/generate \
  -H "Content-Type: application/json" \
  -d '{"prompt":"A rooftop in Marrakech at sunset, terracotta walls, distant Atlas Mountains, watercolor"}' \
  --output marrakech.png
```

`POST /images/generate` accepts JSON and returns raw PNG bytes (`image/png`). The server keeps the image in memory while generating the response and does not save a copy to disk.

| Field | Default | Accepted values |
| --- | --- | --- |
| `prompt` | Required | 3–500 characters after trimming surrounding whitespace |
| `width` | 512 | 256–512 pixels, in multiples of 8 |
| `height` | 512 | 256–512 pixels, in multiples of 8 |
| `steps` | 2 | 1–4 inference steps |

For a faster first test, try a smaller image with one inference step. Paste this request body into Swagger UI.

```json
{
  "prompt": "A blue fishing boat in the harbor of Essaouira, morning light",
  "width": 384,
  "height": 256,
  "steps": 1
}
```

## Health checks

| Endpoint | Success response |
| --- | --- |
| `GET /health/live` | `{"status":"healthy"}` |
| `GET /health/ready` | `{"status":"ready"}` when the image service is initialized |

## Concurrency and errors

Each worker loads its own copy of the model and processes one generation at a time. Use one worker to limit memory usage. If another request arrives while the worker is generating an image, the API returns `503` immediately without queuing it.

| HTTP status | What to do |
| --- | --- |
| `422` | Check the validation details for missing fields, unsupported fields, or values outside the allowed ranges. |
| `503` | Retry after the current generation finishes. If the service is unavailable, check `/health/ready` and the startup logs. |
| `500` | Check the server logs for the exception recorded under `Image generation failed`. |
