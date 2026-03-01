#!/bin/bash
# ================================================
# AutoDL 一键部署脚本
# 基于多模态大模型的中国古诗词视频生成系统
# ================================================

echo "=========================================="
echo "🚀 开始部署古诗词视频生成系统"
echo "=========================================="

# 1. 检查 GPU
echo ""
echo "📊 检查 GPU 状态..."
nvidia-smi

# 2. 创建项目目录
echo ""
echo "📁 创建项目目录..."
cd /root/autodl-tmp
mkdir -p poetry_video_generator
cd poetry_video_generator

# 3. 升级 pip
echo ""
echo "📦 升级 pip..."
pip install --upgrade pip -i https://pypi.tuna.tsinghua.edu.cn/simple

# 4. 安装 PyTorch (如果镜像自带可跳过)
echo ""
echo "🔧 检查 PyTorch..."
python -c "import torch; print(f'PyTorch: {torch.__version__}, CUDA: {torch.cuda.is_available()}')"

# 5. 安装核心依赖
echo ""
echo "📦 安装核心依赖..."
pip install diffusers>=0.30.0 -i https://pypi.tuna.tsinghua.edu.cn/simple
pip install transformers>=4.44.0 -i https://pypi.tuna.tsinghua.edu.cn/simple
pip install accelerate>=0.33.0 -i https://pypi.tuna.tsinghua.edu.cn/simple
pip install safetensors>=0.4.0 -i https://pypi.tuna.tsinghua.edu.cn/simple
pip install openai>=1.40.0 -i https://pypi.tuna.tsinghua.edu.cn/simple
pip install moviepy>=1.0.3 -i https://pypi.tuna.tsinghua.edu.cn/simple
pip install imageio>=2.34.0 -i https://pypi.tuna.tsinghua.edu.cn/simple
pip install imageio-ffmpeg>=0.4.9 -i https://pypi.tuna.tsinghua.edu.cn/simple
pip install Pillow>=10.0.0 -i https://pypi.tuna.tsinghua.edu.cn/simple

# 6. 预下载模型（可选，会占用时间但后续运行更快）
echo ""
echo "📥 预下载模型（这一步会比较久，约10-30分钟）..."
echo "如果想跳过，按 Ctrl+C 终止，模型会在首次运行时自动下载"
echo ""

python << 'EOF'
from huggingface_hub import snapshot_download
import os

# 设置缓存目录到数据盘（AutoDL的/root/autodl-tmp不会被清理）
os.environ['HF_HOME'] = '/root/autodl-tmp/huggingface'

print("下载 SDXL 模型...")
try:
    snapshot_download(
        repo_id="stabilityai/stable-diffusion-xl-base-1.0",
        local_dir_links=True,
        resume_download=True
    )
    print("✅ SDXL 下载完成")
except Exception as e:
    print(f"⚠️ SDXL 下载失败: {e}")

print("\n下载 CogVideoX 模型...")
try:
    snapshot_download(
        repo_id="THUDM/CogVideoX-5b-I2V",
        local_dir_links=True,
        resume_download=True
    )
    print("✅ CogVideoX 下载完成")
except Exception as e:
    print(f"⚠️ CogVideoX 下载失败: {e}")
EOF

echo ""
echo "=========================================="
echo "✅ 环境部署完成！"
echo "=========================================="
echo ""
echo "接下来请："
echo "1. 上传项目代码到 /root/autodl-tmp/poetry_video_generator/"
echo "2. 设置 API 密钥: export DEEPSEEK_API_KEY='your-key'"
echo "3. 运行: python main.py --interactive"
echo ""
