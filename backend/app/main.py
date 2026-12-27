from fastapi import FastAPI

from app.repair_orders import router as repair_orders_router

app = FastAPI(title="WrenchFlow API")
app.include_router(repair_orders_router)

@app.get("/health", summary="Health Check", description="Check the health status of the API")
def health() -> dict[str, str]:
    return {"status": "ok"}