from fastapi import APIRouter, Query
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
