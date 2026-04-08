from fastapi import FastAPI
from app.routers import hello, webhook_uipath

app = FastAPI()

# Incluir routers
app.include_router(hello.router)
app.include_router(webhook_uipath.router)