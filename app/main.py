from fastapi import FastAPI

app = FastAPI(title="NKO Reporting Service")


@app.get("/health")
def health():
    return {"status": "ok"}