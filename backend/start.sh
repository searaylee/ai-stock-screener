#!/bin/bash

# AI Stock Screener Backend 启动脚本

echo "正在启动 AI Stock Screener Backend..."

# 检查Python环境
if ! command -v python3 &> /dev/null; then
    echo "错误：未找到Python3，请先安装Python 3.8+"
    exit 1
fi

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo "创建虚拟环境..."
    python3 -m venv venv
fi

# 激活虚拟环境
echo "激活虚拟环境..."
source venv/bin/activate

# 安装依赖
echo "安装依赖..."
pip install -r requirements.txt

# 检查.env文件
if [ ! -f ".env" ]; then
    echo "警告：未找到.env文件，正在复制.env.example..."
    cp .env.example .env
    echo "请编辑.env文件，填入DeepSeek API密钥"
fi

# 启动服务
echo "启动FastAPI服务..."
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
