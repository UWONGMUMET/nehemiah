from asyncio.threads import to_thread
from contextlib import asynccontextmanager
from threading import Event, Thread

from fastapi import FastAPI

from app.modules.inbox.routes import router
from app.modules.reminders.routes import router as reminders_router
from app.modules.inbox.scheduler import run_inbox_scheduler

@asynccontextmanager
async def lifespan(_app: FastAPI):
    stop_event = Event()
    scheduler = Thread(
        target=run_inbox_scheduler,
        args=(stop_event,),
        name="inbox-scheduler"
    )
    scheduler.start()

    try:
        yield
    finally:
        stop_event.set()
        await to_thread(scheduler.join)

app = FastAPI(title="nehemiah", lifespan=lifespan)
app.include_router(router)
app.include_router(reminders_router)

@app.get("/health")
def health() -> dict[str, str]:
    return {
        "status": "ok"
    }