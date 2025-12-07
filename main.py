from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from backend.routes import debate_router
import os

app = FastAPI(
    title="双子星AI辩论台",
    description="支持多种AI模型的实时辩论平台",
    version="2.0.0"
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(debate_router)

# 静态文件服务
frontend_dir = os.path.join(os.path.dirname(__file__), "frontend")
if os.path.exists(frontend_dir):
    app.mount("/static", StaticFiles(directory=frontend_dir), name="static")

@app.get("/")
async def root():
    """返回主页"""
    index_path = os.path.join(frontend_dir, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"message": "双子星AI辩论台 API", "docs": "/docs"}

@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "ok", "message": "服务正常运行"}

@app.get("/.well-known/{path:path}")
async def well_known_handler(path: str):
    """处理.well-known请求，避免404日志"""
    return {"status": "ignored"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="warning"  # 改为warning减少日志输出
    )
