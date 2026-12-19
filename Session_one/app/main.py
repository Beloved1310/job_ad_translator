"""main.py: the HTTP layer. Read the request, call the service, return the response.

WHAT IS IN HERE
  logging setup         One log line per request. HTTP library noise turned down.
  app                   The FastAPI app. Also serves static/ (the page) and samples/.
  get_model_client()    Creates the GeminiClient once and reuses it. Tests swap in a fake here.
  home()                GET /                -> the page (static/index.html).
  translate()           POST /api/translate  -> calls translate_advert(), returns JSON.
  handle_app_error()    Turns any AppError into its status code and friendly message.

HOW IT CONNECTS
  The only file that knows about HTTP.
  Browser (static/app.js) -> translate() -> service.translate_advert() -> back as JSON.

SOFTWARE SKILL -> AI ENGINEERING
  A normal REST route. Nothing AI-specific happens here, and that's the point: the AI
  part sits behind the same API layer as any other feature you have built.
"""

import logging
from functools import lru_cache
from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from Session_one.app.config import settings
from Session_one.app.errors import AppError, error_response
from Session_one.app.llm import GeminiClient
from Session_one.app.schemas import TranslateRequest, TranslateResponse
from Session_one.app.service import ModelClient, translate_advert

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
# The HTTP libraries log every request at INFO. We keep them quiet.
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpx2").setLevel(logging.WARNING)
logger = logging.getLogger("job_ad_translator")

APP_DIR = Path(__file__).parent
SAMPLES_DIR = APP_DIR.parent / "samples"

app = FastAPI(title="Job Ad Translator")
app.mount("/static", StaticFiles(directory=APP_DIR / "static"), name="static")
app.mount("/samples", StaticFiles(directory=SAMPLES_DIR), name="samples")


@lru_cache
def get_model_client() -> ModelClient:
    """Create the Gemini client once and reuse it. Tests replace this with a fake."""
    return GeminiClient(settings)


@app.get("/")
def home() -> FileResponse:
    """Serve the single page."""
    return FileResponse(APP_DIR / "static" / "index.html")


# FastAPI fills this in by calling get_model_client(). Tests swap in a fake model here.
ModelDependency = Annotated[ModelClient, Depends(get_model_client)]


@app.post("/api/translate")
def translate(request: TranslateRequest, model_client: ModelDependency) -> TranslateResponse:
    """Translate the pasted advert."""
    return translate_advert(request.advert, model_client)


@app.exception_handler(AppError)
def handle_app_error(request: Request, error: AppError) -> JSONResponse:
    """Turn any of our named errors into its HTTP status and friendly message."""
    status, message = error_response(error)
    # Log the error name and internal reason. These never contain the advert or the key.
    logger.warning("translate failed error=%s reason=%s", type(error).__name__, error)
    return JSONResponse(status_code=status, content={"error": message})
