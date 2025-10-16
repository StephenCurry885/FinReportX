from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from starlette.middleware.cors import CORSMiddleware
from .deps import get_settings, logger
from .api import nlu as api_nlu
from .api import plan as api_plan
from .api import rag as api_rag
from .api import generate as api_generate
from .api import evaluate as api_evaluate
from .utils.security import sanitize_payload

app = FastAPI(title="FinReportX")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def access_logger(request: Request, call_next):
    body = await request.body()
    try:
        payload = body.decode('utf-8')[:1000]
    except Exception:
        payload = str(body)[:1000]
    logger.info(f"REQUEST {request.method} {request.url.path} payload={payload}")
    resp = await call_next(request)
    return resp


@app.get("/health")
async def health():
    s = get_settings()
    return {"status": "ok", "index_ready": s.index_ready}


app.include_router(api_nlu.router, prefix="/nlu", tags=["nlu"])
app.include_router(api_plan.router, prefix="/plan", tags=["plan"])
app.include_router(api_rag.router, prefix="/rag", tags=["rag"])
app.include_router(api_generate.router, prefix="/generate", tags=["generate"])
app.include_router(api_evaluate.router, prefix="/evaluate", tags=["evaluate"])
