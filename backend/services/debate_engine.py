import uuid
import asyncio
from datetime import datetime
from typing import Dict, List, Optional
from ..models.schemas import (
    DebateStartRequest, 
    DebateMessage, 
    DebateStatusResponse,
    SideConfig
)
from ..adapters import (
    QwenAdapter,
    DoubaoAdapter,
    DeepSeekAdapter,
    ClaudeAdapter,
    OllamaAdapter
)


class DebateEngine:
    """辩论引擎核心逻辑"""
    
    def __init__(self):
        self.debates: Dict[str, dict] = {}  # 存储辩论会话
        self.adapter_map = {
            "qwen": QwenAdapter,
            "doubao": DoubaoAdapter,
            "deepseek": DeepSeekAdapter,
            "claude": ClaudeAdapter,
            "ollama": OllamaAdapter,
        }
    
    def _create_adapter(self, config: SideConfig):
        """根据配置创建AI适配器"""
        adapter_class = self.adapter_map.get(config.provider)
        if not adapter_class:
            raise ValueError(f"不支持的AI提供商: {config.provider}")
        
        kwargs = {"model": config.model}
        if config.provider == "ollama":
            kwargs["ollama_url"] = config.ollama_url
        else:
            kwargs["api_key"] = config.api_key
        
        return adapter_class(**kwargs)
    
    def _build_system_prompt(self, topic: str, stance: str, role: str, custom_prompt: str = None) -> str:
        """构建系统提示词"""
        # 如果有自定义提示词，优先使用
        if custom_prompt:
            base_prompt = custom_prompt
        else:
            role_name = "正方" if role == "pro" else "反方"
            stance_text = f"，你的立场是：{stance}" if stance else ""
            
            base_prompt = f"""你是一场辩论赛的{role_name}辩手{stance_text}。

请注意：
1. 你需要清晰地阐述自己的观点和论据
2. 针对对方的论点进行有力的反驳
3. 保持逻辑清晰、论据充分
4. 语言要有说服力，但保持礼貌和专业
5. 每次发言控制在200-300字左右"""
        
        return f"""{base_prompt}

辩题：{topic}

请开始你的辩论发言。"""
    
    def _build_response_prompt(self, topic: str, stance: str, role: str, opponent_speech: str, custom_prompt: str = None) -> str:
        """构建回应提示词"""
        role_name = "正方" if role == "pro" else "反方"
        opponent_name = "反方" if role == "pro" else "正方"
        stance_text = f"，你的立场是：{stance}" if stance else ""
        
        # 如果有自定义提示词，添加到开头
        base_prompt = custom_prompt if custom_prompt else f"你是一场辩论赛的{role_name}辩手{stance_text}。"
        
        return f"""{base_prompt}

辩题：{topic}

{opponent_name}刚才的发言：
{opponent_speech}

请针对对方的观点进行回应和反驳，同时进一步阐述你的观点。每次发言控制在200-300字左右。"""
    
    async def start_debate(self, request: DebateStartRequest) -> str:
        """开始辩论，返回debate_id"""
        debate_id = str(uuid.uuid4())
        
        # 创建适配器
        try:
            pro_adapter = self._create_adapter(request.pro_side)
            con_adapter = self._create_adapter(request.con_side)
        except Exception as e:
            raise ValueError(f"创建AI适配器失败: {str(e)}")
        
        # 初始化辩论会话
        self.debates[debate_id] = {
            "status": "in_progress",
            "topic": request.topic,
            "pro_side": request.pro_side,
            "con_side": request.con_side,
            "pro_adapter": pro_adapter,
            "con_adapter": con_adapter,
            "first_speaker": request.first_speaker,
            "max_rounds": request.max_rounds,
            "current_round": 0,
            "messages": [],
            "error": None,
            "history": {
                "pro": [],
                "con": []
            }
        }
        
        # 启动辩论协程
        asyncio.create_task(self._run_debate(debate_id))
        
        return debate_id
    
    async def _run_debate(self, debate_id: str):
        """执行辩论流程"""
        debate = self.debates[debate_id]
        
        try:
            topic = debate["topic"]
            max_rounds = debate["max_rounds"]
            first_speaker = debate["first_speaker"]
            
            # 确定发言顺序
            if first_speaker == "pro":
                first_side = "pro"
                second_side = "con"
            else:
                first_side = "con"
                second_side = "pro"
            
            # 开始多轮辩论
            for round_num in range(1, max_rounds + 1):
                debate["current_round"] = round_num
                
                # 第一方发言
                await self._make_speech(
                    debate_id=debate_id,
                    side=first_side,
                    round_num=round_num,
                    is_first=(round_num == 1)
                )
                
                # 第二方发言
                await self._make_speech(
                    debate_id=debate_id,
                    side=second_side,
                    round_num=round_num,
                    is_first=(round_num == 1)
                )
            
            # 辩论完成
            debate["status"] = "completed"
            
        except Exception as e:
            debate["status"] = "error"
            debate["error"] = str(e)
    
    async def _make_speech(self, debate_id: str, side: str, round_num: int, is_first: bool = False):
        """执行一次发言"""
        debate = self.debates[debate_id]
        
        # 检查是否被停止
        if debate["status"] == "stopped":
            return
        
        side_config = debate[f"{side}_side"]
        adapter = debate[f"{side}_adapter"]
        opponent_side = "con" if side == "pro" else "pro"
        
        # 获取自定义提示词
        custom_prompt = side_config.system_prompt
        
        # 构建消息上下文
        messages = []
        
        if is_first and len(debate["history"][side]) == 0:
            # 首轮开篇陈述
            system_prompt = self._build_system_prompt(
                topic=debate["topic"],
                stance=side_config.stance or "",
                role=side,
                custom_prompt=custom_prompt
            )
            messages.append({"role": "user", "content": system_prompt})
        else:
            # 获取对方最后一次发言
            if debate["history"][opponent_side]:
                last_opponent_speech = debate["history"][opponent_side][-1]
                response_prompt = self._build_response_prompt(
                    topic=debate["topic"],
                    stance=side_config.stance or "",
                    role=side,
                    opponent_speech=last_opponent_speech,
                    custom_prompt=custom_prompt
                )
                messages.append({"role": "user", "content": response_prompt})
            else:
                # 如果对方还没发言（后发方首轮），使用开篇提示
                system_prompt = self._build_system_prompt(
                    topic=debate["topic"],
                    stance=side_config.stance or "",
                    role=side,
                    custom_prompt=custom_prompt
                )
                messages.append({"role": "user", "content": system_prompt})
        
        # 调用AI获取回复（重试机制）
        max_retries = 2
        for attempt in range(max_retries + 1):
            try:
                content = await adapter.chat(messages)
                break
            except Exception as e:
                if attempt == max_retries:
                    raise Exception(f"{side_config.provider} 调用失败: {str(e)}")
                await asyncio.sleep(1)  # 重试前等待
        
        # 保存消息
        message = DebateMessage(
            round=round_num,
            speaker=side,
            provider=side_config.provider,
            model=side_config.model,
            content=content,
            timestamp=datetime.utcnow().isoformat() + "Z"
        )
        
        debate["messages"].append(message)
        debate["history"][side].append(content)
    
    def get_debate_status(self, debate_id: str) -> Optional[DebateStatusResponse]:
        """获取辩论状态"""
        if debate_id not in self.debates:
            return None
        
        debate = self.debates[debate_id]
        
        return DebateStatusResponse(
            debate_id=debate_id,
            status=debate["status"],
            current_round=debate["current_round"],
            max_rounds=debate["max_rounds"],
            messages=debate["messages"],
            error=debate["error"]
        )
    
    def stop_debate(self, debate_id: str) -> bool:
        """停止辩论"""
        if debate_id not in self.debates:
            return False
        
        debate = self.debates[debate_id]
        if debate["status"] == "in_progress":
            debate["status"] = "stopped"
        
        return True
    
    def cleanup_debate(self, debate_id: str):
        """清理辩论会话（可选）"""
        if debate_id in self.debates:
            del self.debates[debate_id]


# 全局辩论引擎实例
debate_engine = DebateEngine()
