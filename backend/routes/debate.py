from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
from ..models.schemas import (
    DebateStartRequest,
    DebateStartResponse,
    DebateStatusResponse,
    DebateStopResponse,
    OllamaHealthRequest,
    OllamaHealthResponse,
)
from ..services import debate_engine
from ..services.export_service import ExportService
from ..adapters.ollama_adapter import OllamaAdapter
from typing import Dict

router = APIRouter(prefix="/api", tags=["debate"])


@router.post("/debate/start", response_model=DebateStartResponse)
async def start_debate(request: DebateStartRequest):
    """开始辩论"""
    try:
        debate_id = await debate_engine.start_debate(request)
        return DebateStartResponse(
            debate_id=debate_id,
            status="started",
            message="辩论已开始"
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"启动辩论失败: {str(e)}")


@router.get("/debate/{debate_id}/status", response_model=DebateStatusResponse)
async def get_debate_status(debate_id: str):
    """获取辩论状态"""
    status = debate_engine.get_debate_status(debate_id)
    if status is None:
        raise HTTPException(status_code=404, detail="辩论不存在")
    return status


@router.post("/debate/{debate_id}/stop", response_model=DebateStopResponse)
async def stop_debate(debate_id: str):
    """停止辩论"""
    success = debate_engine.stop_debate(debate_id)
    if not success:
        raise HTTPException(status_code=404, detail="辩论不存在")
    
    return DebateStopResponse(
        debate_id=debate_id,
        status="stopped",
        message="辩论已终止"
    )


@router.post("/health/ollama", response_model=OllamaHealthResponse)
async def check_ollama_health(request: OllamaHealthRequest):
    """检查Ollama服务健康状态"""
    try:
        models = await OllamaAdapter.get_available_models(request.ollama_url)
        return OllamaHealthResponse(
            status="ok",
            available_models=models,
            message="连接成功"
        )
    except Exception as e:
        return OllamaHealthResponse(
            status="error",
            available_models=None,
            message=str(e)
        )


@router.post("/export/{format}")
async def export_debate(format: str, debate_data: Dict):
    """导出辩论记录
    
    支持格式: txt, md, png, jpg
    """
    try:
        format_lower = format.lower()
        
        if format_lower == 'txt':
            content = ExportService.export_to_txt(debate_data)
            return Response(
                content=content.encode('utf-8'),
                media_type="text/plain",
                headers={"Content-Disposition": f"attachment; filename=debate_{debate_data.get('id', 'export')}.txt"}
            )
        
        elif format_lower == 'md':
            content = ExportService.export_to_md(debate_data)
            return Response(
                content=content.encode('utf-8'),
                media_type="text/markdown",
                headers={"Content-Disposition": f"attachment; filename=debate_{debate_data.get('id', 'export')}.md"}
            )
        
        elif format_lower in ['png', 'jpg']:
            content = ExportService.export_to_image(debate_data, format_lower)
            media_type = "image/png" if format_lower == 'png' else "image/jpeg"
            return Response(
                content=content,
                media_type=media_type,
                headers={"Content-Disposition": f"attachment; filename=debate_{debate_data.get('id', 'export')}.{format_lower}"}
            )
        
        else:
            raise HTTPException(status_code=400, detail="不支持的导出格式")
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"导出失败: {str(e)}")
