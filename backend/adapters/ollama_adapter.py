import httpx
from typing import List, Dict
from .base import AIAdapter


class OllamaAdapter(AIAdapter):
    """Ollama本地模型适配器"""
    
    def __init__(self, api_key: str = None, model: str = "qwen:7b", ollama_url: str = "http://localhost:11434", **kwargs):
        super().__init__(api_key, **kwargs)
        self.model = model
        self.ollama_url = ollama_url.rstrip("/")
    
    async def chat(self, messages: List[Dict[str, str]], **kwargs) -> str:
        """调用Ollama本地API"""
        
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": kwargs.get("temperature", 0.7),
            }
        }
        
        async with httpx.AsyncClient(timeout=120.0) as client:
            try:
                response = await client.post(
                    f"{self.ollama_url}/api/chat",
                    json=payload
                )
                response.raise_for_status()
                data = response.json()
                return data["message"]["content"]
            except httpx.ConnectError:
                raise Exception(f"无法连接到Ollama服务({self.ollama_url})，请确保Ollama已启动")
            except httpx.HTTPStatusError as e:
                raise Exception(f"Ollama API调用失败: {e.response.status_code} - {e.response.text}")
            except Exception as e:
                raise Exception(f"Ollama API调用错误: {str(e)}")
    
    @staticmethod
    async def get_available_models(ollama_url: str = "http://localhost:11434") -> List[str]:
        """获取Ollama可用的模型列表"""
        ollama_url = ollama_url.rstrip("/")
        
        async with httpx.AsyncClient(timeout=10.0) as client:
            try:
                response = await client.get(f"{ollama_url}/api/tags")
                response.raise_for_status()
                data = response.json()
                return [model["name"] for model in data.get("models", [])]
            except Exception:
                raise Exception("无法获取Ollama模型列表")
