from fastapi import FastAPI

app = FastAPI(title="WrenchFlow API")


@app.get("/health", summary="Health Check", description="Check the health status of the API")
def health() -> dict[str, str]:
    return {"status": "ok"}    