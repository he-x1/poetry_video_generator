#!/bin/bash
# ================================================
# AutoDL 运行脚本
# ================================================

# 设置环境变量
export HF_HOME=/root/autodl-tmp/huggingface
export HF_ENDPOINT=https://hf-mirror.com

# 设置 DeepSeek API 密钥（请替换为你的密钥）
export DEEPSEEK_API_KEY="your-deepseek-api-key-here"

# 进入项目目录
cd /root/autodl-tmp/poetry_video_generator

# 运行
echo "🎬 启动古诗词视频生成系统..."
python main.py --interactive
