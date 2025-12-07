import httpx
from typing import List, Dict
from .base import AIAdapter


class ClaudeAdapter(AIAdapter):
    """Claude适配器"""
    
    def __init__(self, api_key: str = None, model: str = "claude-3-5-sonnet-20241022", **kwargs):
        super().__init__(api_key, **kwargs)
        self.model = model
        self.base_url = "https://api.anthropic.com"
    
    async def chat(self, messages: List[Dict[str, str]], **kwargs) -> str:
        """调用Claude API"""
        if not self.api_key:
            raise ValueError("Claude API密钥未配置")
        
        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json"
        }
        
        # Claude API需要单独的system消息
        system_message = ""
        formatted_messages = []
        
        for msg in messages:
            if msg["role"] == "system":
                system_message = msg["content"]
            else:
                formatted_messages.append(msg)
        
        payload = {
            "model": self.model,
            "messages": formatted_messages,
            "max_tokens": kwargs.get("max_tokens", 4096),
            "temperature": kwargs.get("temperature", 0.7),
        }
        
        if system_message:
            payload["system"] = system_message
        
        async with httpx.AsyncClient(timeout=60.0) as client:
            try:
                response = await client.post(
                    f"{self.base_url}/v1/messages",
                    json=payload,
                    headers=headers
                )
                response.raise_for_status()
                data = response.json()
                return data["content"][0]["text"]
            except httpx.HTTPStatusError as e:
                raise Exception(f"Claude API调用失败: {e.response.status_code} - {e.response.text}")
            except Exception as e:
                raise Exception(f"Claude API调用错误: {str(e)}")
