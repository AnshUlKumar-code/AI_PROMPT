from fastapi import APIRouter, HTTPException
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
