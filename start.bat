@echo off
chcp 65001 >nul
cls
echo ================================================
echo          双子星AI辩论台 - 启动程序
echo ================================================
echo.

echo [1/3] 检查Python环境...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [X] 未检测到Python，请先安装Python 3.10或更高版本
    echo.
    echo 下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)
echo [√] Python环境正常
echo.

echo [2/3] 检查依赖包...
pip show fastapi >nul 2>&1
if %errorlevel% neq 0 (
    echo [!] 检测到缺少依赖，正在自动安装...
    echo.
    pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
    if %errorlevel% neq 0 (
        echo [X] 依赖安装失败，请检查网络或手动运行:
        echo     pip install -r requirements.txt
        pause
        exit /b 1
    )
    echo [√] 依赖安装完成
) else (
    echo [√] 依赖已就绪
)
echo.

echo [3/3] 启动服务...
echo.
echo ================================================
echo  服务地址: http://localhost:8000
echo  API文档: http://localhost:8000/docs
echo ================================================
echo.
echo 提示: 按 Ctrl+C 可停止服务
echo.

python main.py

if %errorlevel% neq 0 (
    echo.
    echo [X] 服务启动失败，请检查错误信息
    pause
)

