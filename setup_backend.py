# setup_backend.py
import os

PROJECT = "aiprompto_backend"

files = {
    "requirements.txt": """fastapi==0.104.1
uvicorn[standard]==0.24.0
motor==3.3.1
python-dotenv==1.0.0
pydantic==2.5.0
""",
    ".env": """MONGO_URI=mongodb+srv://<db_username>:<db_password>@cluster0.xwaejux.mongodb.net/?appName=Cluster0
DB_NAME=aiprompto
""",
    "app/__init__.py": "",
    "app/database.py": """from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
import os
load_dotenv()
MONGO_URI = os.getenv("MONGO_URI")
DB_NAME = os.getenv("DB_NAME", "aiprompto")
client = AsyncIOMotorClient(MONGO_URI)
database = client[DB_NAME]
categories_collection = database["categories"]
works_collection = database["works"]
conditions_collection = database["conditions"]
adkeys_collection = database["adkeys"]
fcm_tokens_collection = database["fcm_tokens"]
""",
    "app/schemas.py": """from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
class TokenRequest(BaseModel):
    token: str
    device_id: str
    app_version: Optional[str] = None
    os_version: Optional[str] = None
class ApiCategory(BaseModel):
    id: str
    name: str
    image_url: Optional[str] = None
    order: Optional[int] = None
class CategoriesResponse(BaseModel):
    success: bool
    data: Optional[List[ApiCategory]] = None
    cached: Optional[bool] = None
class ConditionData(BaseModel):
    _id: str
    __v: int = 0
    createdAt: str
    url: str
    termsAdnConditions: str
class ConditionsResponse(BaseModel):
    success: bool
    message: str
    data: ConditionData
class AdsData(BaseModel):
    bannerAd: Optional[str] = None
    intestrialAd: Optional[str] = None
    rewardedAd: Optional[str] = None
    nativeAd: Optional[str] = None
    adCounter: Optional[int] = None
    adShowAfter: Optional[int] = None
class AdsKeysResponse(BaseModel):
    success: bool
    data: Optional[AdsData] = None
class ApiWork(BaseModel):
    id: str
    title: str
    description: Optional[str] = None
    image_url: Optional[str] = None
    tags: Optional[List[str]] = None
    category_id: Optional[str] = None
class WorksResponse(BaseModel):
    success: bool
    page: Optional[int] = None
    limit: Optional[int] = None
    count: Optional[int] = None
    works: Optional[List[ApiWork]] = None
class BaseResponse(BaseModel):
    success: bool
    message: str
""",
    "app/routers/categories.py": """from fastapi import APIRouter
from app.database import categories_collection
from app.schemas import CategoriesResponse, ApiCategory
router = APIRouter()
@router.get("/get-all-categories", response_model=CategoriesResponse)
async def get_all_categories():
    cursor = categories_collection.find().sort("order", 1)
    categories = await cursor.to_list(length=None)
    data = [ApiCategory(id=str(c["_id"]), name=c["name"], image_url=c.get("image_url"), order=c.get("order")) for c in categories]
    return CategoriesResponse(success=True, data=data, cached=False)
""",
    "app/routers/conditions.py": """from fastapi import APIRouter
from app.database import conditions_collection
from app.schemas import ConditionsResponse, ConditionData
from datetime import datetime
router = APIRouter()
@router.get("/get-privacy-policy", response_model=ConditionsResponse)
async def get_conditions():
    condition = await conditions_collection.find_one({}, sort=[("created_at", -1)])
    if not condition:
        data = ConditionData(_id="placeholder", __v=0, createdAt=datetime.utcnow().isoformat(), url="", termsAdnConditions="No privacy policy available.")
        return ConditionsResponse(success=False, message="No privacy policy found", data=data)
    data = ConditionData(_id=str(condition["_id"]), __v=0, createdAt=condition.get("created_at", datetime.utcnow()).isoformat(), url=condition.get("url", ""), termsAdnConditions=condition.get("terms_and_conditions", ""))
    return ConditionsResponse(success=True, message="Privacy policy fetched", data=data)
""",
    "app/routers/adkeys.py": """from fastapi import APIRouter
from app.database import adkeys_collection
from app.schemas import AdsKeysResponse, AdsData
router = APIRouter()
@router.get("/get-keys", response_model=AdsKeysResponse)
async def get_ad_keys():
    ad_keys = await adkeys_collection.find_one({})
    if not ad_keys:
        return AdsKeysResponse(success=True, data=AdsData())
    data = AdsData(bannerAd=ad_keys.get("banner_ad"), intestrialAd=ad_keys.get("intestrial_ad"), rewardedAd=ad_keys.get("rewarded_ad"), nativeAd=ad_keys.get("native_ad"), adCounter=ad_keys.get("ad_counter"), adShowAfter=ad_keys.get("ad_show_after"))
    return AdsKeysResponse(success=True, data=data)
""",
    "app/routers/works.py": """from fastapi import APIRouter, Query
from app.database import works_collection
from app.schemas import WorksResponse, ApiWork
router = APIRouter()
@router.get("/get-all-works", response_model=WorksResponse)
async def get_all_works(page: int = Query(1, ge=1), limit: int = Query(20, ge=1, le=100)):
    skip = (page - 1) * limit
    cursor = works_collection.find().skip(skip).limit(limit)
    works = await cursor.to_list(length=limit)
    total = await works_collection.count_documents({})
    works_list = [ApiWork(id=str(w["_id"]), title=w["title"], description=w.get("description"), image_url=w.get("image_url"), tags=w.get("tags", []), category_id=str(w["category_id"]) if w.get("category_id") else None) for w in works]
    return WorksResponse(success=True, page=page, limit=limit, count=total, works=works_list)
@router.get("/search-works", response_model=WorksResponse)
async def search_works_by_tag(tag: str = Query(..., min_length=1), page: int = Query(1, ge=1), limit: int = Query(100, ge=1, le=100)):
    skip = (page - 1) * limit
    filter_query = {"tags": {"$regex": tag, "$options": "i"}}
    cursor = works_collection.find(filter_query).skip(skip).limit(limit)
    works = await cursor.to_list(length=limit)
    total = await works_collection.count_documents(filter_query)
    works_list = [ApiWork(id=str(w["_id"]), title=w["title"], description=w.get("description"), image_url=w.get("image_url"), tags=w.get("tags", []), category_id=str(w["category_id"]) if w.get("category_id") else None) for w in works]
    return WorksResponse(success=True, page=page, limit=limit, count=total, works=works_list)
""",
    "app/routers/fcm.py": """from fastapi import APIRouter, HTTPException
from app.database import fcm_tokens_collection
from app.schemas import TokenRequest, BaseResponse
router = APIRouter()
@router.post("/fcm/register", response_model=BaseResponse)
async def register_fcm_token(request: TokenRequest):
    try:
        await fcm_tokens_collection.update_one({"device_id": request.device_id}, {"$set": request.dict(exclude_unset=True)}, upsert=True)
        return BaseResponse(success=True, message="FCM token registered successfully")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
""",
    "app/routers/__init__.py": "",
    "app/main.py": """from fastapi import FastAPI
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
""",
    "seed_data.py": """import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
import os
from datetime import datetime
load_dotenv()
async def seed():
    client = AsyncIOMotorClient(os.getenv("MONGO_URI"))
    db = client[os.getenv("DB_NAME", "aiprompto")]
    await db.categories.delete_many({})
    await db.works.delete_many({})
    await db.conditions.delete_many({})
    await db.adkeys.delete_many({})
    await db.fcm_tokens.delete_many({})
    cat1 = await db.categories.insert_one({"name": "AI Art", "image_url": "https://example.com/aiart.jpg", "order": 1, "created_at": datetime.utcnow()})
    cat2 = await db.categories.insert_one({"name": "Prompt Engineering", "image_url": "https://example.com/prompt.jpg", "order": 2, "created_at": datetime.utcnow()})
    await db.works.insert_many([
        {"title": "Neon Cityscape", "description": "A cyberpunk city generated by Stable Diffusion", "image_url": "https://example.com/neon.jpg", "tags": ["cyberpunk", "city", "neon"], "category_id": cat1.inserted_id, "created_at": datetime.utcnow()},
        {"title": "Fantasy Dragon", "description": "Epic dragon in a magical forest", "image_url": "https://example.com/dragon.jpg", "tags": ["dragon", "fantasy", "epic"], "category_id": cat1.inserted_id, "created_at": datetime.utcnow()},
        {"title": "How to write prompts for DALL‑E", "description": "Best practices for detailed prompts", "image_url": "https://example.com/promptguide.jpg", "tags": ["tutorial", "dalle", "prompt"], "category_id": cat2.inserted_id, "created_at": datetime.utcnow()}
    ])
    await db.conditions.insert_one({"url": "https://yourapp.com/privacy", "terms_and_conditions": "This is the privacy policy content. You can edit this later.", "created_at": datetime.utcnow()})
    await db.adkeys.insert_one({"banner_ad": "ca-app-pub-xxx/banner", "intestrial_ad": "ca-app-pub-xxx/interstitial", "rewarded_ad": "ca-app-pub-xxx/rewarded", "native_ad": "ca-app-pub-xxx/native", "ad_counter": 3, "ad_show_after": 2})
    print("✅ Database seeded with sample data!")
    await client.close()
if __name__ == "__main__":
    asyncio.run(seed())
"""
}

os.makedirs(PROJECT, exist_ok=True)
os.makedirs(os.path.join(PROJECT, "app", "routers"), exist_ok=True)

for path, content in files.items():
    full = os.path.join(PROJECT, path)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"Created: {full}")

print("\n✅ Backend generated successfully!")
print(f"\nNext steps:")
print(f"1. cd {PROJECT}")
print("2. Edit .env file – replace <db_username> and <db_password> with your MongoDB Atlas credentials")
print("3. pip install -r requirements.txt")
print("4. python seed_data.py")
print("5. uvicorn app.main:app --reload")