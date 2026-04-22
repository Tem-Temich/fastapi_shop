from fastapi import FastAPI

from app.api.v1.auth import router as auth_router
from app.api.v1.orders import router as orders_router
from app.api.v1.products import router as products_router
import app.models as shop_models  # noqa: F401

app = FastAPI(
    title="FastAPI Shop",
    version="0.1.0",
)

app.include_router(auth_router, prefix="/api/v1")
app.include_router(products_router, prefix="/api/v1")
app.include_router(orders_router, prefix="/api/v1")


@app.get("/")
def root():
    return {"message": "FastAPI Shop is running"}


@app.get("/health")
def health_check():
    return {"status": "ok"}
