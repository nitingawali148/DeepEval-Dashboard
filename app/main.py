from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from .data import METRICS, RESULTS, INFO

HERE = Path(__file__).resolve().parent

app = FastAPI(title="DeepEval Dashboard", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
app.mount("/static", StaticFiles(directory=str(HERE / "static")), name="static")

templates = Jinja2Templates(directory=str(HERE / "templates"))


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse("dashboard.html", {"request": request})


@app.get("/api/info")
def info():
    return INFO


@app.get("/api/metrics")
def metrics(target: str = None):
    if target and target not in ("all", ""):
        return {"metrics": [m for m in METRICS if m["target"] == target]}
    return {"metrics": METRICS}


@app.post("/api/run")
async def run(request: Request):
    body = await request.json()
    metric_id = body.get("metric_id", "")
    sample_idx = int(body.get("sample_idx", 0))
    key = f"{metric_id}:{sample_idx}"
    result = RESULTS.get(key) or RESULTS.get(f"{metric_id}:0")
    if not result:
        return {"ok": False, "error": f"No result for {metric_id}", "metric_id": metric_id}
    return result


@app.post("/api/judge")
async def set_judge(request: Request):
    body = await request.json()
    return {
        "provider": body.get("provider", "groq"),
        "model": body.get("model") or "llama-3.1-8b-instant",
    }
