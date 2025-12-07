import httpx
from typing import List, Dict
from .base import AIAdapter


class DeepSeekAdapter(AIAdapter):
    """DeepSeek适配器"""
    
    def __init__(self, api_key: str = None, model: str = "deepseek-chat", **kwargs):
        super().__init__(api_key, **kwargs)
        self.model = model
        self.base_url = "https://api.deepseek.com"
    
    async def chat(self, messages: List[Dict[str, str]], **kwargs) -> str:
        """调用DeepSeek API"""
        if not self.api_key:
            raise ValueError("DeepSeek API密钥未配置")
        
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
                raise Exception(f"DeepSeek API调用失败: {e.response.status_code} - {e.response.text}")
            except Exception as e:
                raise Exception(f"DeepSeek API调用错误: {str(e)}")
