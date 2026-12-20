from contextlib import asynccontextmanager
from datetime import datetime
from pathlib import Path

from fastapi import FastAPI, Form, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from . import database as db

BASE_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


@asynccontextmanager
async def lifespan(_: FastAPI):
    db.init_db()
    yield


app = FastAPI(title="One Focus", lifespan=lifespan)


def _require_horizon(horizon: str) -> None:
    if horizon not in db.HORIZONS:
        raise HTTPException(status_code=404, detail="Неизвестный горизонт")


def _card_response(request: Request, horizon: str) -> HTMLResponse:
    context = {"request": request, "card": db.build_card(horizon)}
    return templates.TemplateResponse(request, "partials/horizon_card.html", context)


@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    cards = {horizon: db.build_card(horizon) for horizon in db.HORIZON_ORDER}
    context = {
        "request": request,
        "cards": cards,
        "completed_count": db.count_completed(),
        "server_now": datetime.now().strftime("%d.%m.%Y %H:%M"),
    }
    return templates.TemplateResponse(request, "index.html", context)


@app.get("/stats", response_class=HTMLResponse)
def stats():
    return HTMLResponse(f"Выполнено: {db.count_completed()}")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/focus/{horizon}", response_class=HTMLResponse)
def create_focus(request: Request, horizon: str, content: str = Form("")):
    _require_horizon(horizon)
    content = content.strip()
    if content:
        db.set_focus(horizon, content)
    return _card_response(request, horizon)


@app.post("/focus/item/{item_id}", response_class=HTMLResponse)
def edit_focus(request: Request, item_id: int, content: str = Form("")):
    item = db.get_item(item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Запись не найдена")
    content = (content or "").strip()
    if content:
        db.update_content(item_id, content)
    return _card_response(request, item["horizon"])


@app.post("/focus/item/{item_id}/status", response_class=HTMLResponse)
def set_item_status(request: Request, item_id: int, status: str = Form(...)):
    if status not in db.VALID_STATUSES:
        raise HTTPException(status_code=400, detail="Недопустимый статус")
    item = db.get_item(item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Запись не найдена")
    if status == "active":
        latest = db.get_latest(item["horizon"])
        if latest is None or latest["id"] != item_id:
            raise HTTPException(status_code=400, detail="Вернуть в работу можно только текущий фокус")
    db.set_status(item_id, status)
    return _card_response(request, item["horizon"])


@app.delete("/focus/item/{item_id}", response_class=HTMLResponse)
def delete_focus_item(request: Request, item_id: int):
    item = db.get_item(item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Запись не найдена")
    db.delete_item(item_id)
    return _card_response(request, item["horizon"])
