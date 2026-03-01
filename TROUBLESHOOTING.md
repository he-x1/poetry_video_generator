# 故障排除指南

## 问题：SSL 握手超时 (SSL Handshake Timeout)

### 错误信息
```
httpx.ConnectTimeout: _ssl.c:980: The handshake operation timed out
```

### 原因分析

这是在从 Hugging Face Hub 下载大模型时常见的网络问题：

1. **网络访问限制**：中国大陆访问 Hugging Face 经常出现连接超时
2. **模型体积大**：SDXL 模型约 7GB，下载时间长，容易超时
3. **没有断点续传**：原代码缺少 `resume_download=True` 参数

---

## 解决方案

### 方案一：使用 HuggingFace 镜像（推荐）

已修改代码自动使用 `hf-mirror.com` 镜像。运行前设置环境变量：

```bash
# 方法 1: 临时设置（当前终端会话）
export HF_ENDPOINT=https://hf-mirror.com

# 方法 2: 永久设置（添加到 ~/.bashrc）
echo 'export HF_ENDPOINT="https://hf-mirror.com"' >> ~/.bashrc
source ~/.bashrc

# 方法 3: 运行配置脚本
bash setup_mirror.sh
```

### 方案二：预下载模型

在正式运行前，先单独下载模型：

```bash
# 下载 SDXL 模型（约 7GB）
python download_models.py --model sdxl

# 下载 CogVideoX 模型（约 10GB）
python download_models.py --model cogvideo

# 下载所有模型
python download_models.py --model all

# 使用 ModelScope 镜像
python download_models.py --model sdxl --mirror modelscope
```

### 方案三：使用本地模型路径

如果已通过其他方式下载模型（如 ModelScope），可以直接指定本地路径：

```python
# 修改 main.py 中的初始化代码
from modules import ImageGenerator, VideoGenerator

# 使用本地模型
image_generator = ImageGenerator(
    local_model_path="/path/to/sdxl-model"
)
video_generator = VideoGenerator(
    local_model_path="/path/to/cogvideo-model"
)
```

### 方案四：增加超时时间

编辑 `~/.bashrc` 添加：

```bash
export HF_TIMEOUT=3600  # 设置超时为 1 小时
export CURL_TIMEOUT=3600
```

### 方案五：使用代理

如果有代理服务器：

```bash
export HTTP_PROXY=http://127.0.0.1:7890
export HTTPS_PROXY=http://127.0.0.1:7890
```

---

## 代码修改说明

已对以下文件进行修改，增加了镜像支持和断点续传功能：

### `modules/image_generator.py`

```python
import os
# 设置 HuggingFace 镜像（必须在导入 diffusers 之前设置）
os.environ['HF_ENDPOINT'] = os.getenv('HF_ENDPOINT', 'https://hf-mirror.com')

# 增加断点续传参数
self.pipe = StableDiffusionXLPipeline.from_pretrained(
    model_source,
    resume_download=True,  # 支持断点续传
)
```

### `modules/video_generator.py`

同样的修改应用到视频生成模块。

---

## 验证修复

运行以下命令测试：

```bash
# 设置镜像
export HF_ENDPOINT=https://hf-mirror.com

# 测试模型下载
python -c "
from diffusers import StableDiffusionXLPipeline
print('测试下载 SDXL 模型...')
pipe = StableDiffusionXLPipeline.from_pretrained(
    'stabilityai/stable-diffusion-xl-base-1.0',
    torch_dtype='auto',
    variant='fp16',
    resume_download=True
)
print('下载成功！')
"
```

---

## 常见问题

### Q: 下载速度很慢怎么办？

A: 
1. 使用 ModelScope 镜像（阿里云源）：`pip install modelscope`
2. 非高峰期下载（如深夜）
3. 使用 AutoDL 等云平台的模型预下载功能

### Q: 下载中断后需要重新下载吗？

A: 不需要。修改后的代码支持断点续传（`resume_download=True`），中断后重新运行会继续下载。

### Q: 如何检查模型是否已下载？

A: 模型缓存在 `~/.cache/huggingface/hub/` 目录，检查该目录是否有 `models--stabilityai--stable-diffusion-xl-base-1.0` 文件夹。

---

## 完整操作流程

```bash
# 1. 配置镜像
export HF_ENDPOINT=https://hf-mirror.com

# 2. 预下载模型
python download_models.py --model all

# 3. 运行主程序
cd /root/autodl-tmp/poetry_video_generator
python main.py --interactive
```
