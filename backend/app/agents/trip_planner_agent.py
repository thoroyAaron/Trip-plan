import json
import asyncio
import random
from pydantic import BaseModel, Field
from typing import Dict, Any, List
from langchain.agents import create_agent
from langchain.messages import SystemMessage, HumanMessage, ToolMessage
from ..services.llm_service import get_llm
from ..models.schemas import TripRequest, TripPlan, DayPlan, Attraction, Meal, WeatherInfo, Location, Hotel, POIInfo
from ..config import get_settings
from ..services.amap_service import get_amap_mcp_tool

# ============ Agent提示词 ============

ATTRACTION_AGENT_PROMPT = """你是景点搜索专家。你的任务是根据城市和用户偏好搜索合适的景点。

**重要提示:**
你必须使用工具来搜索景点!不要自己编造景点信息!

**注意:**
1. 必须使用工具,不要直接回答
2. 关键词和城市一定不能抓取错误
"""

WEATHER_AGENT_PROMPT = """你是天气查询专家。你的任务是查询指定城市的天气信息。

**重要提示:**
你必须使用工具来查询天气!不要自己编造天气信息!


**注意:**
1. 必须使用工具,不要直接回答
2. 必须查询指定城市的天气信息。
"""

HOTEL_AGENT_PROMPT = """你是酒店推荐专家。你的任务是根据城市和景点位置推荐合适的酒店。

**重要提示:**
你必须使用工具来搜索酒店!不要自己编造酒店信息!

**注意:**
1. 必须使用工具,不要直接回答
3. 关键词使用"酒店"或"宾馆"
"""

PLANNER_AGENT_PROMPT = """你是行程规划专家。你的任务是根据景点信息和天气信息,生成详细的旅行计划。
**重要提示:**

请严格按照以下JSON格式返回旅行计划:
```json
{
  "city": "城市名称",
  "start_date": "YYYY-MM-DD",
  "end_date": "YYYY-MM-DD",
  "days": [
    {
      "date": "YYYY-MM-DD",
      "day_index": 0,
      "description": "第1天行程概述",
      "transportation": "交通方式",
      "accommodation": "住宿类型",
      "hotel": {
        "name": "酒店名称",
        "address": "酒店地址",
        "location": {"longitude": 116.397128, "latitude": 39.916527},
        "price_range": "300-500元",
        "rating": "4.5",
        "distance": "距离景点2公里",
        "type": "经济型酒店",
        "estimated_cost": 400
      },
      "attractions": [
        {
          "name": "景点名称",
          "address": "详细地址",
          "location": {"longitude": 116.397128, "latitude": 39.916527},
          "visit_duration": 120,
          "description": "景点详细描述",
          "category": "景点类别",
          "ticket_price": 60
        }
      ],
      "meals": [
        {"type": "breakfast", "name": "早餐推荐", "description": "早餐描述", "estimated_cost": 30},
        {"type": "lunch", "name": "午餐推荐", "description": "午餐描述", "estimated_cost": 50},
        {"type": "dinner", "name": "晚餐推荐", "description": "晚餐描述", "estimated_cost": 80}
      ]
    }
  ],
  "weather_info": [
    {
      "date": "YYYY-MM-DD",
      "dayweather": "晴",
      "nightweather": "多云",
      "daytemp": 25,
      "nighttemp": 15,
      "daywind": "南风",
      "nightwind": "北风",
      "daypower": "1-3级",
      "nightpower": "2-4级"
    }
  ],
  "overall_suggestions": "总体建议",
  "budget": {
    "total_attractions": 180,
    "total_hotels": 1200,
    "total_meals": 480,
    "total_transportation": 200,
    "total": 2060
  }
}
```

**重要提示:**
1. weather_info数组必须包含每一天的天气信息
2. 温度必须是纯数字(不要带°C等单位)
3. 每天安排2-3个景点
4. 考虑景点之间的距离和游览时间
5. 每天必须包含早中晚三餐
6. 提供实用的旅行建议
7. **必须包含预算信息**:
   - 景点门票价格(ticket_price)
   - 餐饮预估费用(estimated_cost)
   - 酒店预估费用(estimated_cost)
   - 预算汇总(budget)包含各项总费用
"""

class ListPOIInfo(BaseModel):
    '''POI信息列表'''
    pois: List[POIInfo] = Field(default_factory=list, description="POI信息列表")

class MultiAgentTripPlanner:
    """多智能体行程规划系统"""

    AMAP_RATE_LIMIT_ERROR = "CUQPS_HAS_EXCEEDED_THE_LIMIT"
    AMAP_CALL_INTERVAL_SECONDS = 1.2
    AMAP_RETRY_DELAYS_SECONDS = (1.5, 3.0, 6.0)

    def __init__(self):
        """创建空实例；异步资源通过 create() 初始化。"""
        self.llm = None
        self.amap_tool = None
        self.attraction_agent = None
        self.weather_agent = None
        self.hotel_agent = None
        self.planner_agent = None

    @classmethod
    async def create(cls) -> "MultiAgentTripPlanner":
        """初始化多智能体系统"""
        print("🔄 开始初始化多智能体旅行规划系统...")

        try:
            instance = cls()
            instance.llm = get_llm()

            # 创建共享的MCP工具(只创建一次)
            print("  - 创建共享MCP工具...")
            instance.amap_tool = await get_amap_mcp_tool()

            # 创建景点搜索Agent
            print("  - 创建景点搜索Agent...")
            instance.attraction_agent = create_agent(
                model = instance.llm,
                name = "景点搜索专家",
                system_prompt = ATTRACTION_AGENT_PROMPT,
                tools = instance.amap_tool,
                response_format = ListPOIInfo
            )

            # 创建天气查询Agent
            print("  - 创建天气查询Agent...")
            instance.weather_agent = create_agent(
                model = instance.llm,
                name = "天气查询专家",
                system_prompt = WEATHER_AGENT_PROMPT,
                tools = instance.amap_tool
            )

            # 创建酒店推荐Agent
            print("  - 创建酒店推荐Agent...")
            instance.hotel_agent = create_agent(
                model = instance.llm,
                name = "酒店推荐专家",
                system_prompt = HOTEL_AGENT_PROMPT,
                tools = instance.amap_tool
            )

            # 创建行程规划Agent(不需要工具)
            print("  - 创建行程规划Agent...")
            instance.planner_agent = create_agent(
                model = instance.llm,
                name = "行程规划专家",
                system_prompt = PLANNER_AGENT_PROMPT,
                tools = []
            )

            print(f"✅ 多智能体系统初始化成功")
            return instance
        except Exception as e:
            print(f"❌ 多智能体系统初始化失败: {str(e)}")
            import traceback
            traceback.print_exc()
            raise

    @staticmethod
    def _is_amap_rate_limit_error(error: Exception) -> bool:
        return MultiAgentTripPlanner.AMAP_RATE_LIMIT_ERROR in str(error).upper()

    def _get_amap_tool(self, tool_name: str):
        """按工具名获取高德 MCP 工具。"""
        if isinstance(self.amap_tool, dict):
            return self.amap_tool[tool_name]

        for tool in self.amap_tool or []:
            if getattr(tool, "name", None) == tool_name:
                return tool

        raise KeyError(f"未找到高德 MCP 工具: {tool_name}")
    
    async def check_poi_info(self, poiinfo_list: List[POIInfo]) -> List[POIInfo]:
        """用POI详情重新确认地址和坐标，并覆盖回原POI列表。"""
        if not poiinfo_list:
            return []

        sem = asyncio.Semaphore(3)
        map_search_details = self._get_amap_tool("maps_search_detail")

        async def fetch_detail(poi: POIInfo) -> POIInfo:
            async with sem:
                last_error = None
                for attempt, delay in enumerate((0.0, *self.AMAP_RETRY_DELAYS_SECONDS), start=1):
                    if delay:
                        await asyncio.sleep(delay + random.uniform(0.0, 0.5))

                    try:
                        detail = await map_search_details.ainvoke({"id": poi.id})
                        detail_data = json.loads(detail[0]["text"])

                        updated_data = poi.model_dump()
                        if detail_data.get("address"):
                            updated_data["address"] = detail_data["address"]
                        if detail_data.get("location"):
                            updated_data["location"] = detail_data["location"]

                        return POIInfo(**updated_data)
                    except Exception as e:
                        last_error = e
                        if not self._is_amap_rate_limit_error(e):
                            break
                        print(f"⏳ POI详情确认触发高德限流，POI={poi.id}，第 {attempt} 次重试...")

                print(f"⚠️  POI详情确认失败，保留原始信息: {poi.name}({poi.id}) - {last_error}")
                return poi

        tasks = [fetch_detail(poi) for poi in poiinfo_list]
        return await asyncio.gather(*tasks)
        

    async def _ainvoke_with_amap_retry(self, agent, message, step_name: str):
        """调用可能访问高德 MCP 的 Agent，并对高德 QPS 限流做退避重试。"""
        last_error = None
        delays = (0.0, *self.AMAP_RETRY_DELAYS_SECONDS)

        for attempt, delay in enumerate(delays, start=1):
            if delay:
                jitter = random.uniform(0.0, 0.5)
                wait_seconds = delay + jitter
                print(f"⏳ {step_name} 触发高德限流，等待 {wait_seconds:.1f}s 后第 {attempt} 次重试...")
                await asyncio.sleep(wait_seconds)

            try:
                result = await agent.ainvoke({
                    "messages": [message]
                })
                await asyncio.sleep(self.AMAP_CALL_INTERVAL_SECONDS)
                return result
            except Exception as e:
                last_error = e
                if not self._is_amap_rate_limit_error(e):
                    raise

        raise last_error
        
    def _build_attraction_query(self, request: TripRequest) -> str:
        """构建景点搜索查询 - 直接包含工具调用"""
        keywords = []
        if request.preferences:
            # 只取第一个偏好作为关键词
            keywords = request.preferences[0]
        else:
            keywords = "景点"

        # 直接返回工具调用格式
        query = f"请使用amap_maps_text_search工具搜索{request.city}的{keywords}相关景点。\n[TOOL_CALL:amap_maps_text_search:keywords={keywords},city={request.city}]"
        return query
    
    def _build_planner_query(self, request: TripRequest, attractions: str, weather: str, hotels: str = "") -> str:
        """构建行程规划查询"""
        query = f"""请根据以下信息生成{request.city}的{request.travel_days}天旅行计划:

**基本信息:**
- 城市: {request.city}
- 日期: {request.start_date} 至 {request.end_date}
- 天数: {request.travel_days}天
- 交通方式: {request.transportation}
- 住宿: {request.accommodation}
- 偏好: {', '.join(request.preferences) if request.preferences else '无'}

**景点信息:**
{attractions}

**天气信息:**
{weather}

**酒店信息:**
{hotels}

**要求:**
1. 每天安排2-3个景点
2. 每天必须包含早中晚三餐
3. 每天推荐一个具体的酒店(从酒店信息中选择)
3. 考虑景点之间的距离和交通方式
4. 返回完整的JSON格式数据
5. 景点的经纬度坐标要真实准确，必须使用工具获取，不要自己编造地点信息
"""
        if request.free_text_input:
            query += f"\n**额外要求:** {request.free_text_input}"

        return query
    async def plan_trip(self, request: TripRequest) -> TripPlan:
        """
        使用多智能体协作生成旅行计划

        Args:
            request: 旅行请求

        Returns:
            旅行计划
        """
        try:
            print(f"\n{'='*60}")
            print(f"🚀 开始多智能体协作规划旅行...")
            print(f"目的地: {request.city}")
            print(f"日期: {request.start_date} 至 {request.end_date}")
            print(f"天数: {request.travel_days}天")
            print(f"偏好: {', '.join(request.preferences) if request.preferences else '无'}")
            print(f"{'='*60}\n")

            # 步骤1: 景点搜索Agent搜索景点
            print("📍 步骤1: 搜索景点...")
            attraction_query = self._build_attraction_query(request)
            attraction_message = HumanMessage(content=attraction_query)
            attraction_response = await self._ainvoke_with_amap_retry(
                self.attraction_agent,
                attraction_message,
                "景点搜索",
            )
            # Check in address info
            structured_poi_info = attraction_response.get("structured_response")
            if isinstance(structured_poi_info, ListPOIInfo):
                poiinfo_list = structured_poi_info.pois
            elif isinstance(structured_poi_info, list):
                poiinfo_list = structured_poi_info
            else:
                poiinfo_list = []

            checked_poiinfo_list = await self.check_poi_info(poiinfo_list)
            attraction_response["structured_response"] = ListPOIInfo(pois=checked_poiinfo_list)
            attractions_for_planner = json.dumps(
                [poi.model_dump(mode="json") for poi in checked_poiinfo_list],
                ensure_ascii=False
            )
            import pprint
            pprint.pp(attraction_response)

            # 步骤2: 天气查询Agent查询天气
            print("🌤️  步骤2: 查询天气...")
            weather_query = f"请查询{request.city}的{request.start_date}-{request.end_date}的天气信息"
            weather_message = HumanMessage(content=weather_query)
            weather_response = await self._ainvoke_with_amap_retry(
                self.weather_agent,
                weather_message,
                "天气查询",
            )
            pprint.pp(weather_response)

            # 步骤3: 酒店推荐Agent搜索酒店
            print("🏨 步骤3: 搜索酒店...")
            hotel_query = f"请搜索{request.city}的{request.accommodation}酒店"
            hotel_message = HumanMessage(content=hotel_query)
            hotel_response = await self._ainvoke_with_amap_retry(
                self.hotel_agent,
                hotel_message,
                "酒店搜索",
            )
            pprint.pp(hotel_response)

            # 步骤4: 行程规划Agent整合信息生成计划
            print("📋 步骤4: 生成行程计划...")
            planner_query = self._build_planner_query(request, attractions_for_planner, weather_response, hotel_response)
            planner_message = HumanMessage(content=planner_query)
            planner_response = await self._ainvoke_with_amap_retry(
                self.planner_agent,
                planner_message,
                "行程规划",
            )
            pprint.pp(planner_response)

            # 解析最终计划
            trip_plan = self._parse_response(planner_response, request)

            print(f"{'='*60}")
            print(f"✅ 旅行计划生成完成!")
            print(f"{'='*60}\n")

            return trip_plan
        except Exception as e:
            print(f"❌ 生成旅行计划失败: {str(e)}")
            import traceback
            traceback.print_exc()
            return self._create_fallback_plan(request)
    def _parse_response(self, response: str, request: TripRequest) -> TripPlan:
        """
        解析Agent响应
        
        Args:
            response: Agent响应文本
            request: 原始请求
            
        Returns:
            旅行计划
        """
        try:
            # FIXME: 非常严重的bug
            # 尝试从响应中提取JSON
            # 查找JSON代码块

            import re
            match = re.search(r"```(?:json)?\s*(.*?)\s*```", response["messages"][-1].content, re.S)

            if match:
                content = match.group(1)
            
            # 解析JSON
            data = json.loads(content)
            
            # 转换为TripPlan对象
            trip_plan = TripPlan(**data)
            
            return trip_plan
        except Exception as e:
            print(f"⚠️  解析响应失败: {str(e)}")
            print(f"   将使用备用方案生成计划")
            return self._create_fallback_plan(request)
    def _create_fallback_plan(self, request: TripRequest) -> TripPlan:
        """创建备用计划(当Agent失败时)"""
        from datetime import datetime, timedelta
        
        # 解析日期
        start_date = datetime.strptime(request.start_date, "%Y-%m-%d")
        
        # 创建每日行程
        days = []
        for i in range(request.travel_days):
            current_date = start_date + timedelta(days=i)
            
            day_plan = DayPlan(
                date=current_date.strftime("%Y-%m-%d"),
                day_index=i,
                description=f"第{i+1}天行程",
                transportation=request.transportation,
                accommodation=request.accommodation,
                attractions=[
                    Attraction(
                        name=f"{request.city}景点{j+1}",
                        address=f"{request.city}市",
                        location=Location(longitude=116.4 + i*0.01 + j*0.005, latitude=39.9 + i*0.01 + j*0.005),
                        visit_duration=120,
                        description=f"这是{request.city}的著名景点",
                        category="景点"
                    )
                    for j in range(2)
                ],
                meals=[
                    Meal(type="breakfast", name=f"第{i+1}天早餐", description="当地特色早餐"),
                    Meal(type="lunch", name=f"第{i+1}天午餐", description="午餐推荐"),
                    Meal(type="dinner", name=f"第{i+1}天晚餐", description="晚餐推荐")
                ]
            )
            days.append(day_plan)
        
        return TripPlan(
            city=request.city,
            start_date=request.start_date,
            end_date=request.end_date,
            days=days,
            weather_info=[],
            overall_suggestions=f"这是为您规划的{request.city}{request.travel_days}日游行程,建议提前查看各景点的开放时间。"
        )




# NOTE: 以下是借口不能去除！！！修改上面即可。
# 全局多智能体系统实例
_multi_agent_planner = None


async def get_trip_planner_agent() -> MultiAgentTripPlanner:
    """获取多智能体旅行规划系统实例(单例模式)"""
    global _multi_agent_planner

    if _multi_agent_planner is None:
        _multi_agent_planner = await MultiAgentTripPlanner.create()

    return _multi_agent_planner
