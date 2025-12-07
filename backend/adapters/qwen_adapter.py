import httpx
from typing import List, Dict
from .base import AIAdapter


class QwenAdapter(AIAdapter):
    """通义千问适配器"""
    
    def __init__(self, api_key: str = None, model: str = "qwen-max", **kwargs):
        super().__init__(api_key, **kwargs)
        self.model = model
        self.base_url = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    
    async def chat(self, messages: List[Dict[str, str]], **kwargs) -> str:
        """调用通义千问API"""
        if not self.api_key:
            raise ValueError("通义千问API密钥未配置")
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": kwargs.get("temperature", 0.7),
        }
        
        async with httpx.AsyncClient(timeout=60.0) as client:
            try:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    json=payload,
                    headers=headers
                )
                response.raise_for_status()
                data = response.json()
                return data["choices"][0]["message"]["content"]
            except httpx.HTTPStatusError as e:
                raise Exception(f"通义千问API调用失败: {e.response.status_code} - {e.response.text}")
            except Exception as e:
                raise Exception(f"通义千问API调用错误: {str(e)}")
