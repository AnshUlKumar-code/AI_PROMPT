from fastapi import APIRouter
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
