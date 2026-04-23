from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, status
from fastapi.security import APIKeyHeader
from typing import Optional
from bson import ObjectId
from datetime import datetime
import os
import shutil

from app.database import categories_collection, works_collection, conditions_collection, adkeys_collection

router = APIRouter(prefix="/admin", tags=["Admin"])

API_KEY = "your-secret-admin-key-123"  # CHANGE THIS!
api_key_header = APIKeyHeader(name="X-API-Key")

def verify_api_key(api_key: str = Depends(api_key_header)):
    if api_key != API_KEY:
        raise HTTPException(status_code=403, detail="Invalid API Key")
    return api_key

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/categories", status_code=status.HTTP_201_CREATED)
async def create_category(name: str = Form(...), image_url: Optional[str] = Form(None), order: Optional[int] = Form(None), _ = Depends(verify_api_key)):
    new_cat = {"name": name, "image_url": image_url, "order": order or 0, "created_at": datetime.utcnow()}
    result = await categories_collection.insert_one(new_cat)
    new_cat["_id"] = str(result.inserted_id)
    return {"success": True, "data": new_cat}

@router.put("/categories/{category_id}")
async def update_category(category_id: str, name: Optional[str] = Form(None), image_url: Optional[str] = Form(None), order: Optional[int] = Form(None), _ = Depends(verify_api_key)):
    update_data = {}
    if name is not None: update_data["name"] = name
    if image_url is not None: update_data["image_url"] = image_url
    if order is not None: update_data["order"] = order
    if not update_data:
        raise HTTPException(status_code=400, detail="No fields to update")
    result = await categories_collection.update_one({"_id": ObjectId(category_id)}, {"$set": update_data})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Category not found")
    return {"success": True, "message": "Category updated"}

@router.delete("/categories/{category_id}")
async def delete_category(category_id: str, _ = Depends(verify_api_key)):
    result = await categories_collection.delete_one({"_id": ObjectId(category_id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Category not found")
    return {"success": True, "message": "Category deleted"}

@router.post("/works", status_code=status.HTTP_201_CREATED)
async def create_work(title: str = Form(...), description: Optional[str] = Form(None), category_id: str = Form(...), tags: str = Form(...), image: UploadFile = File(...), _ = Depends(verify_api_key)):
    ext = image.filename.split(".")[-1]
    safe = f"{datetime.utcnow().timestamp()}.{ext}"
    path = os.path.join(UPLOAD_DIR, safe)
    with open(path, "wb") as buffer:
        shutil.copyfileobj(image.file, buffer)
    image_url = f"/uploads/{safe}"
    tags_list = [t.strip() for t in tags.split(",") if t.strip()]
    new_work = {
        "title": title,
        "description": description,
        "image_url": image_url,
        "tags": tags_list,
        "category_id": ObjectId(category_id),
        "created_at": datetime.utcnow(),
    }
    result = await works_collection.insert_one(new_work)
    new_work["_id"] = str(result.inserted_id)
    new_work["category_id"] = category_id
    return {"success": True, "data": new_work}

@router.put("/works/{work_id}")
async def update_work(work_id: str, title: Optional[str] = Form(None), description: Optional[str] = Form(None), category_id: Optional[str] = Form(None), tags: Optional[str] = Form(None), image: Optional[UploadFile] = File(None), _ = Depends(verify_api_key)):
    update_data = {}
    if title: update_data["title"] = title
    if description: update_data["description"] = description
    if category_id: update_data["category_id"] = ObjectId(category_id)
    if tags:
        update_data["tags"] = [t.strip() for t in tags.split(",") if t.strip()]
    if image:
        ext = image.filename.split(".")[-1]
        safe = f"{datetime.utcnow().timestamp()}.{ext}"
        path = os.path.join(UPLOAD_DIR, safe)
        with open(path, "wb") as buffer:
            shutil.copyfileobj(image.file, buffer)
        update_data["image_url"] = f"/uploads/{safe}"
    if not update_data:
        raise HTTPException(status_code=400, detail="No fields to update")
    result = await works_collection.update_one({"_id": ObjectId(work_id)}, {"$set": update_data})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Work not found")
    return {"success": True, "message": "Work updated"}

@router.delete("/works/{work_id}")
async def delete_work(work_id: str, _ = Depends(verify_api_key)):
    result = await works_collection.delete_one({"_id": ObjectId(work_id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Work not found")
    return {"success": True, "message": "Work deleted"}

@router.put("/ads-keys")
async def update_ads_keys(bannerAd: Optional[str] = Form(None), intestrialAd: Optional[str] = Form(None), rewardedAd: Optional[str] = Form(None), nativeAd: Optional[str] = Form(None), adCounter: Optional[int] = Form(None), adShowAfter: Optional[int] = Form(None), _ = Depends(verify_api_key)):
    update_data = {}
    if bannerAd is not None: update_data["banner_ad"] = bannerAd
    if intestrialAd is not None: update_data["intestrial_ad"] = intestrialAd
    if rewardedAd is not None: update_data["rewarded_ad"] = rewardedAd
    if nativeAd is not None: update_data["native_ad"] = nativeAd
    if adCounter is not None: update_data["ad_counter"] = adCounter
    if adShowAfter is not None: update_data["ad_show_after"] = adShowAfter
    if not update_data:
        raise HTTPException(status_code=400, detail="No fields to update")
    await adkeys_collection.update_one({}, {"$set": update_data}, upsert=True)
    return {"success": True, "message": "Ads keys updated"}

@router.put("/privacy-policy")
async def update_privacy_policy(url: Optional[str] = Form(None), terms_and_conditions: Optional[str] = Form(None), _ = Depends(verify_api_key)):
    await conditions_collection.update_one({}, {"$set": {"url": url or "", "terms_and_conditions": terms_and_conditions or "", "created_at": datetime.utcnow()}}, upsert=True)
    return {"success": True, "message": "Privacy policy updated"}
