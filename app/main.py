from fastapi import FastAPI

from app.api import events, indicators, projects

app = FastAPI(title="NKO Reporting Service")

app.include_router(projects.router)
app.include_router(events.router)
app.include_router(indicators.router)


@app.get("/health")
def health():
    return {"status": "ok"}
