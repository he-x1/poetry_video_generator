# 基于多模态大模型的中国古诗词视频生成系统

## 项目简介

本项目是一个端到端的古诗词视频生成系统，通过级联生成架构（Cascaded Generation System），实现**输入古诗文本，自动输出中国风水墨视频**。

## 技术架构

```
古诗文本输入 → 语义理解与Prompt工程 → 静态画面绘制 → 动态视频生成 → 自动化剪辑
              (DeepSeek-V3)         (SDXL)        (CogVideoX)    (MoviePy)
```

### 核心模块

| 模块 | 角色 | 技术 |
|------|------|------|
| 语义理解 | AI导演 | DeepSeek-V3 API |
| 图像生成 | AI原画师 | Stable Diffusion XL |
| 视频生成 | AI摄影师 | CogVideoX-5b-I2V |
| 后期合成 | AI剪辑师 | MoviePy |

## 环境要求

- **Python**: 3.10+
- **CUDA**: 12.x
- **显存**: 24GB+ (RTX 4090 推荐)
- **硬盘**: 50GB+ (模型缓存)

## 安装步骤

### 1. 创建虚拟环境

```bash
conda create -n poetry_video python=3.10
conda activate poetry_video
```

### 2. 安装 PyTorch (CUDA 12.x)

```bash
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

### 4. 配置 API 密钥

设置环境变量：

```bash
# Windows PowerShell
$env:DEEPSEEK_API_KEY = "your-api-key-here"

# Linux/Mac
export DEEPSEEK_API_KEY="your-api-key-here"
```

或修改 `config.py` 中的 `DEEPSEEK_API_KEY`。

## 使用方法

### 命令行模式

```bash
# 使用示例诗词
python main.py

# 指定诗词
python main.py --poem "静夜思\n李白\n床前明月光，疑是地上霜。举头望明月，低头思故乡。"

# 交互模式
python main.py --interactive

# 仅生成图像（测试用）
python main.py --images-only
```

### Python 代码调用

```python
from main import PoetryVideoGenerator

generator = PoetryVideoGenerator(api_key="your-api-key")

poem = """
望庐山瀑布
李白

日照香炉生紫烟，
遥看瀑布挂前川。
飞流直下三千尺，
疑是银河落九天。
"""

video_path = generator.generate(poem)
print(f"视频已生成: {video_path}")
```

## 输出文件结构

```
outputs/
└── task_20240315_143052/
    ├── script.json          # 分镜脚本
    ├── images/              # 分镜图像
    │   ├── scene_01.png
    │   ├── scene_02.png
    │   └── ...
    ├── videos/              # 分镜视频
    │   ├── scene_01.mp4
    │   ├── scene_02.mp4
    │   └── ...
    └── 静夜思.mp4            # 最终视频
```

## 配置说明

在 `config.py` 中可调整以下参数：

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `IMAGE_WIDTH` | 1280 | 图像宽度 |
| `IMAGE_HEIGHT` | 720 | 图像高度 |
| `IMAGE_SEED` | 8888 | 随机种子（保证风格一致） |
| `VIDEO_NUM_FRAMES` | 49 | 视频帧数 |
| `CROSSFADE_DURATION` | 1.0 | 转场时长（秒） |

## 常见问题

### Q: 显存不足怎么办？

A: 系统已启用以下优化：
- `enable_model_cpu_offload()`: 模型按需加载到 GPU
- `enable_vae_slicing()`: VAE 分片处理
- `enable_vae_tiling()`: VAE 分块处理

如仍不足，可尝试：
1. 降低 `IMAGE_WIDTH` 和 `IMAGE_HEIGHT`
2. 减少 `IMAGE_STEPS` 和 `VIDEO_NUM_INFERENCE_STEPS`

### Q: 生成速度太慢？

A: 单张图像约需 30-60 秒，单个视频约需 3-5 分钟。完整流程（4个场景）约需 20-30 分钟。

### Q: 如何获取 DeepSeek API？

A: 访问 https://platform.deepseek.com 注册并获取 API 密钥。

## 技术细节

### 意象转化

DeepSeek 负责将抽象诗意转化为具体视觉：

- "疑是银河落九天" → 壮观瀑布从云端倾泻
- "举头望明月" → 仰视夜空的远景构图
- "低头思故乡" → 忧郁氛围的俯视镜头

### 风格锁定

所有图像强制添加风格后缀：
```
Traditional Chinese Ink Wash Painting style, 
elegant brushwork, muted colors...
```

### 种子策略

- 基础种子：8888
- 场景种子：8888 + scene_id
- 保证整体一致性的同时，每个场景略有变化

## 许可证

MIT License
