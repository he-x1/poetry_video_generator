# -*- coding: utf-8 -*-
"""
配置文件 - 古诗词视频生成系统
"""

import os
from pathlib import Path

# ==================== API 配置 ====================
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "sk-6fbd42dcdd6d47ce84a2317eb9755763")
DEEPSEEK_BASE_URL = "https://api.deepseek.com/v1"

# ==================== 模型配置 ====================
# SDXL 模型
SDXL_MODEL_ID = "stabilityai/stable-diffusion-xl-base-1.0"

# CogVideoX 模型
COGVIDEO_MODEL_ID = "THUDM/CogVideoX-5b-I2V"

# ==================== 生成参数 ====================
# 图像生成参数
IMAGE_WIDTH = 1280
IMAGE_HEIGHT = 720
IMAGE_STEPS = 30
IMAGE_GUIDANCE_SCALE = 7.5
IMAGE_SEED = 8888  # 固定种子保证风格一致

# 视频生成参数
VIDEO_NUM_FRAMES = 49  # CogVideoX 默认生成49帧
VIDEO_FPS = 8
VIDEO_GUIDANCE_SCALE = 6.0
VIDEO_NUM_INFERENCE_STEPS = 50

# ==================== 风格配置 ====================
# 强制添加的风格后缀
STYLE_SUFFIX = (
    "Traditional Chinese Ink Wash Painting style, "
    "elegant brushwork, muted colors, "
    "artistic atmosphere, cinematic composition, "
    "wide shot, panoramic view, no close-up faces"
)

# 负面提示词
NEGATIVE_PROMPT = (
    "modern elements, cartoon, anime, 3D render, "
    "close-up face, portrait, ugly, deformed, "
    "blurry, low quality, watermark, text, "
    "western style, oil painting, bright saturated colors"
)

# ==================== 路径配置 ====================
BASE_DIR = Path(__file__).parent
OUTPUT_DIR = BASE_DIR / "outputs"
TEMP_DIR = OUTPUT_DIR / "temp"

# 确保输出目录存在
OUTPUT_DIR.mkdir(exist_ok=True)
TEMP_DIR.mkdir(exist_ok=True)

# ==================== 视频合成参数 ====================
CROSSFADE_DURATION = 1.0  # 转场淡入淡出时长（秒）
FINAL_VIDEO_FPS = 24  # 最终视频帧率
