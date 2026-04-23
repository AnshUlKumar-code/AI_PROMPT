# from fastapi import FastAPI
# from fastapi.middleware.cors import CORSMiddleware
# from fastapi.responses import Response
# import os
# from app.routers import categories, conditions, adkeys, works, fcm, admin

# app = FastAPI(title="AI Prompto Backend (MongoDB)", version="1.0")

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# api_prefix = "/api"
# app.include_router(categories.router, prefix=api_prefix)
# app.include_router(conditions.router, prefix=api_prefix)
# app.include_router(adkeys.router, prefix=api_prefix)
# app.include_router(works.router, prefix=api_prefix)
# app.include_router(fcm.router, prefix=api_prefix)
# app.include_router(admin.router)

# # Create uploads directory
# os.makedirs("uploads", exist_ok=True)

# # ---------- Manual file server for admin panel ----------
# ADMIN_DIR = os.path.abspath("admin_panel")

# @app.get("/admin/{file_path:path}")
# async def serve_admin(file_path: str = "index.html"):
#     # Security: prevent path traversal
#     requested = os.path.normpath(os.path.join(ADMIN_DIR, file_path))
#     if not requested.startswith(ADMIN_DIR):
#         return Response("Forbidden", status_code=403)
#     if not os.path.isfile(requested):
#         return Response("Not found", status_code=404)
#     with open(requested, "rb") as f:
#         content = f.read()
#     # MIME types
#     if file_path.endswith(".html"):
#         media_type = "text/html"
#     elif file_path.endswith(".css"):
#         media_type = "text/css"
#     elif file_path.endswith(".js"):
#         media_type = "application/javascript"
#     else:
#         media_type = "application/octet-stream"
#     return Response(content, media_type=media_type)

# # Also directly handle /admin (without a trailing path)
# @app.get("/admin")
# async def admin_root():
#     return await serve_admin("index.html")

# @app.get("/")
# def root():
#     return {"message": "AI Prompto Backend is running"}

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os
from app.routers import categories, conditions, adkeys, works, fcm, admin

app = FastAPI(title="AI Prompto Backend (MongoDB)", version="1.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create uploads directory for images
os.makedirs("uploads", exist_ok=True)

# Mount static files for uploaded images
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# API Routes
api_prefix = "/api"
app.include_router(categories.router, prefix=api_prefix)
app.include_router(conditions.router, prefix=api_prefix)
app.include_router(adkeys.router, prefix=api_prefix)
app.include_router(works.router, prefix=api_prefix)
app.include_router(fcm.router, prefix=api_prefix)
app.include_router(admin.router)

@app.get("/")
def root():
    return {
        "message": "AI Prompto Backend is running",
        "version": "1.0",
        "endpoints": {
            "categories": "/api/get-all-categories",
            "works": "/api/get-all-works",
            "ads_keys": "/api/get-keys",
            "privacy_policy": "/api/get-privacy-policy"
        }
    }

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "uploads_dir": os.path.exists("uploads")
    }