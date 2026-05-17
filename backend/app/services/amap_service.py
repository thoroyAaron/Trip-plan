"""高德地图MCP服务封装"""

from typing import List, Dict, Any, Optional
from langchain_mcp_adapters.client import MultiServerMCPClient
from ..config import get_settings
from ..models.schemas import Location, POIInfo, WeatherInfo, RouteInfo
import json
import asyncio

sem = asyncio.Semaphore(2)  # 控制并发访问MCP工具的数量

# 全局MCP工具实例
_amap_mcp_tool = None


async def get_amap_mcp_tool():
    """
    获取高德地图MCP工具实例(单例模式)
    
    Returns:
        获取MCP tools实例
    """
    global _amap_mcp_tool
    
    if _amap_mcp_tool is None:
        settings = get_settings()
        
        if not settings.amap_api_key:
            raise ValueError("高德地图API Key未配置,请在.env文件中设置AMAP_API_KEY")
        
        # 创建MCP工具 这里直接改为使用Langchain的MCPClient来管理MCP服务实例，简化代码
        client = MultiServerMCPClient(
            {
                "amap-maps": {
                    "url": f"https://mcp.amap.com/sse?key={settings.amap_api_key}",
                    "transport": "sse",
                }
            }
        )
        # stop this code

        _amap_mcp_tool = await client.get_tools()
        
        print(f"✅ 高德地图MCP工具初始化成功`",)
        print(f"   工具数量: {len(_amap_mcp_tool)}")
        
        # 打印可用工具列表
        if _amap_mcp_tool:
            print("   可用工具:")
            for tool in _amap_mcp_tool:  # 只打印前5个
                print(f"     - {tool.name}")
    
    return _amap_mcp_tool


class AmapService:
    """高德地图服务封装类"""
    
    def __init__(self, mcp_tool):
        """初始化服务"""
        self.mcp_tool = mcp_tool
        self.map_tools = {tool.name: tool for tool in self.mcp_tool}
        self.tool_map = self.map_tools
        self.maps_tools = self.map_tools

    async def _helper_search_poi(self, poi_id: str):
        async with sem:
            return await self.map_tools['maps_search_detail'].ainvoke({
                "id": poi_id
            })
    
    async def search_poi(self, keywords: str, city: str, citylimit: bool = True) -> List[POIInfo]:
        """
        搜索POI
        
        Args:
            keywords: 搜索关键词
            city: 城市
            citylimit: 是否限制在城市范围内
            
        Returns:
            POI信息列表
        """
        try:
            # 调用MCP工具
            result = await self.map_tools['maps_text_search'].ainvoke({
                    "keywords": keywords,
                    "city": city,
                    "citylimit": str(citylimit).lower()
            })
            # NOTE:解析成POIinfo对象列表
            data = json.loads(result[0]["text"])
            poi_id = [poi["id"] for poi in data["pois"]]

            tasks = [self._helper_search_poi(poi_id) for poi_id in poi_id]
            details = await asyncio.gather(*tasks)
            POI_list: List[POIInfo] = []
            for detail in details:
                detail_data = json.loads(detail[0]["text"])
                print(detail_data)
                poi_info = POIInfo(**detail_data)
                POI_list.append(poi_info)
            
            
            # Done: 解析实际的POI数据
            return POI_list
            
        except Exception as e:
            print(f"❌ POI搜索失败: {str(e)}")
            return []
    
    async def get_weather(self, city: str) -> List[WeatherInfo]:
        """
        查询天气
        
        Args:
            city: 城市名称
            
        Returns:
            天气信息列表
        """
        try:
            # 调用MCP工具
            weather_result = await self.map_tools['maps_weather'].ainvoke({
                "city": city
            })

            # NOTE: 解析实际的天气数据
            weather_json = json.loads(weather_result[0]["text"])
            weather_info = weather_json["forecasts"]

            weather_list: List[WeatherInfo] = []
            for dayweatherinfo in weather_info:
                weather_list.append(dayweatherinfo)
            
            return weather_list
            
        except Exception as e:
            print(f"❌ 天气查询失败: {str(e)}")
            return []

    async def plan_route(
        self,
        origin: Location,
        destination: Location,
        origin_city: Optional[str] = None,
        destination_city: Optional[str] = None,
        route_type: str = "walking"
    ) -> RouteInfo:
        """
        规划路线
        
        Args:
            origin: 起点经纬度
            destination: 终点经纬度
            origin_city: 起点城市
            destination_city: 终点城市
            route_type: 路线类型 (walking/driving/transit)
            
        Returns:
            路线信息
        """
        try:
            # 根据路线类型选择工具
            tool_map_routeplan = {
                "walking": "maps_direction_walking",
                "driving": "maps_direction_driving",
                "transit": "maps_direction_transit_integrated"
            }
            
            if route_type not in tool_map_routeplan:
                raise ValueError(f"不支持的路线类型: {route_type}")

            tool_name = tool_map_routeplan[route_type]
            
            # 构建参数。高德 MCP 路线规划工具要求 "经度,纬度" 字符串。
            arguments = {
                "origin": f"{origin.longitude},{origin.latitude}",
                "destination": f"{destination.longitude},{destination.latitude}"
            }
            
            # 公共交通需要城市参数
            if route_type == "transit":
                if origin_city:
                    arguments["city"] = origin_city
                if destination_city:
                    arguments["cityd"] = destination_city
            
            # 调用MCP工具
            result = await self.map_tools[tool_name].ainvoke(arguments)
            
            print(f"路线规划结果: {str(result)[:200]}...")
            # NOTE: Done
            route_json = json.loads(result[0]["text"])
            route_info = route_json["route"]["paths"][0]

            route_description: str = ""
            for i in route_info["steps"]:
                route_description += i["instruction"]
                route_description += ","

            return RouteInfo(distance=route_info["distance"],
                             duration=route_info["duration"],
                             route_type=route_type,
                             description=route_description)

        except Exception as e:
            print(f"❌ 路线规划失败: {str(e)}")
            return {}
    
    async def geocode(self, address: str, city: Optional[str] = None) -> Optional[Location]:
        """
        地理编码(地址转坐标)

        Args:
            address: 地址
            city: 城市

        Returns:
            经纬度坐标
        """
        try:
            arguments = {"address": address}
            if city:
                arguments["city"] = city

            result = await self.tool_map['maps_geo'].ainvoke(arguments)

            result_json = json.loads(result[0]["text"])

            address_geo_info = result_json["results"][0]["location"]
            location = Location(address_geo_info)

            # NOTE: 解析实际的坐标数据
            return location

        except Exception as e:
            print(f"❌ 地理编码失败: {str(e)}")
            return None

    async def get_poi_detail(self, poi_id: str) -> Dict[str, Any]:
        """
        获取POI详情

        Args:
            poi_id: POI ID

        Returns:
            POI详情信息
        """
        try:
            result = await self.tool_map['maps_search_detail'].ainvoke({"id": poi_id})

            # 尝试从结果中提取JSON
            result_json = json.loads(result[0]["text"])

            return {"raw": result_json["photo"]}

        except Exception as e:
            print(f"❌ 获取POI详情失败: {str(e)}")
            return {}


# 创建全局服务实例
_amap_service = None


async def get_amap_service() -> AmapService:
    """获取高德地图服务实例(单例模式)"""
    global _amap_service
    
    if _amap_service is None:
        _amap_service = AmapService(await get_amap_mcp_tool())
    
    return _amap_service
