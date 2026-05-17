<<<<<<< HEAD
# Trip-plan
=======
# HelloAgents Trip Planner

一个基于多智能体和地图服务的智能旅行规划应用。用户输入目的地、出行日期、交通方式、住宿偏好和个性化需求后，系统会自动生成包含每日行程、景点安排、酒店推荐、餐饮建议、天气信息、地图位置和预算估算的旅行方案。

## 项目简介

HelloAgents Trip Planner 面向自由行场景，尝试把 LLM 的规划能力和真实地图数据结合起来。后端通过 FastAPI 提供接口，使用 LangChain Agent 编排景点搜索、天气查询、酒店推荐和行程规划等任务；前端使用 Vue 3 构建交互式页面，支持填写旅行偏好、查看生成结果、浏览地图点位和阅读每日行程。

这个项目适合作为 AI Agent 应用实践、旅行规划工具原型、前后端分离项目示例，或地图 API 与大模型结合的学习案例。

## 功能特性

- 智能行程生成：根据城市、日期、天数、交通方式、住宿偏好和自由文本需求生成旅行计划。
- 多智能体协作：拆分景点搜索、天气查询、酒店推荐和最终行程规划职责。
- 地图数据接入：集成高德地图相关能力，查询 POI、天气、路线和坐标信息。
- 可视化结果页：展示行程概览、每日安排、景点位置、天气信息和预算估算。
- 景点图片补充：通过 Unsplash 为景点结果补充图片素材。
- 前后端分离：后端负责 Agent 编排和 API，前端负责表单、结果展示和用户交互。

## 技术栈

**后端**

- Python 3.11+
- FastAPI
- LangChain
- Pydantic
- Uvicorn
- uv

**前端**

- Vue 3
- TypeScript
- Vite
- Ant Design Vue
- Axios
- 高德地图 JS API

**外部服务**

- LLM API，兼容 OpenAI 风格接口
- 高德地图 API
- Unsplash API

## 项目结构

```text
trip-planner/
├── backend/                 # FastAPI 后端
│   ├── app/
│   │   ├── agents/          # 多智能体旅行规划逻辑
│   │   ├── api/             # API 路由
│   │   ├── models/          # Pydantic 数据模型
│   │   └── services/        # 高德、LLM、Unsplash 服务封装
│   ├── tests/               # 后端测试
│   ├── pyproject.toml
│   └── run.py
├── frontend/                # Vue + Vite 前端
│   ├── src/
│   │   ├── components/      # 行程展示组件
│   │   ├── composables/     # 组合式逻辑
│   │   ├── services/        # API 请求封装
│   │   ├── views/           # 页面
│   │   └── router/          # 路由
│   ├── package.json
│   └── vite.config.ts
├── MdFile/                  # 项目记录和问题说明
└── README.md
```

## 环境变量

后端环境变量放在 `backend/.env`。可参考下面的配置项：

```env
AMAP_API_KEY=你的高德地图Key

LLM_API_KEY=你的大模型API Key
LLM_BASE_URL=https://api.openai.com/v1
LLM_MODEL_ID=gpt-4

UNSPLASH_ACCESS_KEY=你的Unsplash Access Key
UNSPLASH_SECRET_KEY=你的Unsplash Secret Key

CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```

前端可在 `frontend/.env` 中配置后端地址：

```env
VITE_API_BASE_URL=http://localhost:8000
```

## 本地运行

### 启动后端

```bash
cd backend
uv sync
uv run python run.py
```

API 默认运行在 `http://localhost:8000`，接口文档地址：

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### 启动前端

```bash
cd frontend
npm install
npm run dev
```

前端默认运行在 `http://localhost:5173`。

## 测试

```bash
cd backend
uv run pytest
```

## 主要接口

- `POST /api/trip/plan`：生成旅行计划
- `GET /api/trip/health`：检查旅行规划服务状态
- `GET /api/map/poi`：搜索 POI
- `GET /api/map/weather`：查询天气
- `POST /api/map/route`：规划路线
- `GET /api/poi/photo`：获取景点图片

## GitHub 仓库简介推荐

可以把仓库 Description 设置为：

```text
AI-powered trip planner built with Vue 3, FastAPI, LangChain agents, Amap, and LLM APIs.
```

中文简介：

```text
基于 Vue 3、FastAPI、LangChain Agent 和高德地图 API 的智能旅行规划应用。
```
>>>>>>> master
