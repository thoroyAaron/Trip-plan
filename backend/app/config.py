from dotenv import load_dotenv
from pydantic_settings import BaseSettings
import os
from pathlib import Path

# load environment variables from .env file
load_dotenv(Path(__file__).resolve().parents[1] / ".env")

class Settings(BaseSettings):
    '''Application configuration settings'''

    app_name:str = "HelloAgentsTripPlanner"
    app_version:str = "0.0.0"
    # Host and port configuration
    host:str = "0.0.0.0"
    port:int = 8000
    # CORS config
    cors_origins:str = "http://localhost:5173,http://localhost:3000,http://127.0.0.1:5173,http://127.0.0.1:3000"
    # AMAP API Config
    amap_api_key:str = ""
    # Unsplash API Config
    unsplash_access_key:str = ""
    unsplash_secret_key:str = ""
    # LLM Config
    openai_api_key:str = ""
    openai_base_url:str = "https://api.openai.com/v1"
    openai_model:str = "gpt-4"
    # Logging config
    log_level:str = "INFO"
    
    def get_cors_origins_list(self) -> list[str]:
        '''Get CORS origins as a list'''
        return [origin.strip() for origin in self.cors_origins.split(',')]

# Create a global settings instance
settings = Settings()

def get_settings() -> Settings:
    '''Get the settings instance'''
    return settings

# 验证必要的配置
def validate_config():
    """验证配置是否完整"""
    errors = []
    warnings = []

    if not settings.amap_api_key:
        errors.append("AMAP_API_KEY未配置")

    # HelloAgentsLLM会自动从LLM_API_KEY读取,不强制要求OPENAI_API_KEY
    llm_api_key = os.getenv("LLM_API_KEY") or os.getenv("OPENAI_API_KEY")
    if not llm_api_key:
        warnings.append("LLM_API_KEY或OPENAI_API_KEY未配置,LLM功能可能无法使用")

    if errors:
        error_msg = "配置错误:\n" + "\n".join(f"  - {e}" for e in errors)
        raise ValueError(error_msg)

    if warnings:
        print("\n⚠️  配置警告:")
        for w in warnings:
            print(f"  - {w}")

    return True

# 打印配置信息(用于调试)
def print_config():
    """打印当前配置(隐藏敏感信息)"""
    print(f"应用名称: {settings.app_name}")
    print(f"版本: {settings.app_version}")
    print(f"服务器: {settings.host}:{settings.port}")
    print(f"高德地图API Key: {'已配置' if settings.amap_api_key else '未配置'}")

    # 检查LLM配置
    llm_api_key = os.getenv("LLM_API_KEY") or os.getenv("OPENAI_API_KEY")
    llm_base_url = os.getenv("LLM_BASE_URL") or settings.openai_base_url
    llm_model = os.getenv("LLM_MODEL_ID") or settings.openai_model

    print(f"LLM API Key: {'已配置' if llm_api_key else '未配置'}")
    print(f"LLM Base URL: {llm_base_url}")
    print(f"LLM Model: {llm_model}")
    print(f"日志级别: {settings.log_level}")
