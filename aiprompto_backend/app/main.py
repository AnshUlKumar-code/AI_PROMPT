from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import categories, conditions, adkeys, works, fcm
app = FastAPI(title="AI Prompto Backend (MongoDB)", version="1.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
api_prefix = "/api"
app.include_router(categories.router, prefix=api_prefix)
app.include_router(conditions.router, prefix=api_prefix)
app.include_router(adkeys.router, prefix=api_prefix)
app.include_router(works.router, prefix=api_prefix)
app.include_router(fcm.router, prefix=api_prefix)
@app.get("/")
def root():
    return {"message": "AI Prompto Backend is running"}
