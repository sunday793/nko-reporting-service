from fastapi import FastAPI

from app.api import events, indicators, projects, reports

app = FastAPI(title="NKO Reporting Service")

app.include_router(projects.router)
app.include_router(events.router)
app.include_router(indicators.router)
app.include_router(reports.router)


@app.get("/health")
def health():
    return {"status": "ok"}
