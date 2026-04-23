from fastapi import APIRouter
from app.database import categories_collection
from app.schemas import CategoriesResponse, ApiCategory
router = APIRouter()
@router.get("/get-all-categories", response_model=CategoriesResponse)
async def get_all_categories():
    cursor = categories_collection.find().sort("order", 1)
    categories = await cursor.to_list(length=None)
    data = [ApiCategory(id=str(c["_id"]), name=c["name"], image_url=c.get("image_url"), order=c.get("order")) for c in categories]
    return CategoriesResponse(success=True, data=data, cached=False)
