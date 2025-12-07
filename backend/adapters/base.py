from abc import ABC, abstractmethod
from typing import List, Dict, Any


class AIAdapter(ABC):
    """AI适配器抽象基类"""
    
    def __init__(self, api_key: str = None, **kwargs):
        self.api_key = api_key
        self.kwargs = kwargs
    
    @abstractmethod
    async def chat(self, messages: List[Dict[str, str]], **kwargs) -> str:
        """
        发送消息并返回AI回复
        
        Args:
            messages: 消息列表，格式 [{"role": "user/assistant", "content": "..."}]
            **kwargs: 其他参数
            
        Returns:
            AI的回复内容
        """
        pass
    
    def _format_messages(self, messages: List[Dict[str, str]]) -> List[Dict[str, str]]:
        """格式化消息，子类可以重写以适配不同的API格式"""
        return messages
