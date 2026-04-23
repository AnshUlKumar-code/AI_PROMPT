from fastapi import APIRouter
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
