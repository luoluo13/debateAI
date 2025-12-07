from pydantic import BaseModel, Field
from typing import Optional, List, Literal
from datetime import datetime


class SideConfig(BaseModel):
    """辩论方配置"""
    provider: Literal["qwen", "doubao", "deepseek", "claude", "ollama"]
    model: str
    api_key: Optional[str] = None
    stance: Optional[str] = None
    ollama_url: Optional[str] = "http://localhost:11434"
    system_prompt: Optional[str] = None


class DebateStartRequest(BaseModel):
    """开始辩论请求"""
    topic: str = Field(..., min_length=1, description="辩论主题")
    pro_side: SideConfig
    con_side: SideConfig
    first_speaker: Literal["pro", "con"] = "pro"
    max_rounds: int = Field(3, ge=1, le=999, description="辩论轮次，0表示无限")


class DebateMessage(BaseModel):
    """辩论消息"""
    round: int
    speaker: Literal["pro", "con"]
    provider: str
    model: str
    content: str
    timestamp: str


class DebateStatusResponse(BaseModel):
    """辩论状态响应"""
    debate_id: str
    status: Literal["in_progress", "completed", "error", "stopped"]
    current_round: int
    max_rounds: int
    messages: List[DebateMessage]
    error: Optional[str] = None


class DebateStartResponse(BaseModel):
    """开始辩论响应"""
    debate_id: str
    status: str
    message: str


class DebateStopResponse(BaseModel):
    """停止辩论响应"""
    debate_id: str
    status: str
    message: str


class OllamaHealthRequest(BaseModel):
    """Ollama健康检查请求"""
    ollama_url: str = "http://localhost:11434"


class OllamaHealthResponse(BaseModel):
    """Ollama健康检查响应"""
    status: Literal["ok", "error"]
    available_models: Optional[List[str]] = None
    message: str
