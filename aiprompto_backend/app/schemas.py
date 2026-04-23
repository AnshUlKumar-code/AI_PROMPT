from pydantic import BaseModel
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
