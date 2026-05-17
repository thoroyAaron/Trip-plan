"""POI about API routes"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional
from ...services.amap_service import get_amap_service
from ...services.unsplash_service import get_unsplash_service

router = APIRouter(prefix="/poi", tags=["POI"])

class POIDetailResponse(BaseModel):
    """POI Detail Response"""
    success: bool
    message: str
    data: Optional[dict] = None

@router.get(
    "/detail/{poi_id}",
    response_model=POIDetailResponse,
    summary="Get POI Detail",
    description="Get detailed information about a POI by its ID, including images"
)
async def get_poi_detail(poi_id: str):
    """
    获取POI详情

    Args:
        poi_id: POI ID
    
    Returns:
        POI Detail Response
    """

    try:
        amap_service = await get_amap_service()
        
        # Call Amap API to get POI detail
        result = await amap_service.get_poi_detail(poi_id)
        
        return POIDetailResponse(
            success=True,
            message="POI detail retrieved successfully",
            data=result
        )
        
    except Exception as e:
        print(f"❌ Failed to get POI detail: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get POI detail: {str(e)}"
        )

@router.get(
    "/search",
    summary="Search POI",
    description="Search for POIs based on keywords"
)
async def search_poi(keywords: str, city: str = "北京"):
    """
    搜索POI

    Args:
        keywords: 搜索关键词
        city: 城市 (默认: 北京)
    
    Returns:
        POI搜索结果
    """

    try:
        amap_service = await get_amap_service()
        
        # Call Amap API to search for POIs
        pois = await amap_service.search_poi(keywords, city)
        
        return {
            "success": True,
            "message": "POI search successful",
            "data": pois
        }
        
    except Exception as e:
        print(f"❌ Failed to search POI: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to search POI: {str(e)}"
        )

@router.get(
    "/photo",
    summary="获取景点图片",
    description="根据景点名称从Unsplash获取图片"
)
async def get_attraction_photo(query: str):
    """
    获取景点图片

    Args:
        name: 景点名称

    Returns:
        图片URL
    """
    try:
        unsplash_service = get_unsplash_service()

        # 搜索景点图片
        photo_url = unsplash_service.get_photo_url(f"{query}")

        if not photo_url:
            # 如果没找到,尝试只用景点名称搜索
            photo_url = unsplash_service.get_photo_url(query)

        return {
            "success": True,
            "message": "获取图片成功",
            "data": {
                "name": query,
                "photo_url": photo_url
            }
        }

    except Exception as e:
        print(f"❌ 获取景点图片失败: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"获取景点图片失败: {str(e)}"
        )
