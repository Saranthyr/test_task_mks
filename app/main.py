from fastapi import FastAPI
from dotenv import load_dotenv

from api import router

load_dotenv()

app = FastAPI(title="Test task API", version="1.0.0")
app.include_router(router)
