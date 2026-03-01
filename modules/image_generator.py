# -*- coding: utf-8 -*-
"""
模块二：风格化图像生成 (The "Painter")
使用 Stable Diffusion XL 生成水墨风格图像
"""

import os
# 设置 HuggingFace 镜像（必须在导入 diffusers 之前设置）
# 国内用户推荐使用 hf-mirror.com
os.environ['HF_ENDPOINT'] = os.getenv('HF_ENDPOINT', 'https://hf-mirror.com')

import torch
from pathlib import Path
from typing import Optional, List
from diffusers import StableDiffusionXLPipeline, DPMSolverMultistepScheduler
from PIL import Image

import sys
sys.path.append("..")
from config import (
    SDXL_MODEL_ID,
    IMAGE_WIDTH, IMAGE_HEIGHT,
    IMAGE_STEPS, IMAGE_GUIDANCE_SCALE, IMAGE_SEED,
    STYLE_SUFFIX, NEGATIVE_PROMPT,
    OUTPUT_DIR
)


class ImageGenerator:
    """AI原画师 - 负责生成水墨风格的分镜图"""
    
    def __init__(self, model_id: str = None, device: str = None, local_model_path: str = None):
        self.model_id = model_id or SDXL_MODEL_ID
        self.local_model_path = local_model_path  # 本地模型路径（优先使用）
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.pipe = None
        self.generator = None
        
    def load_model(self):
        """加载SDXL模型"""
        # 优先使用本地路径
        model_source = self.local_model_path or self.model_id
        print(f"正在加载 SDXL 模型: {model_source}")
        print(f"使用设备: {self.device}")
        
        # 加载模型
        self.pipe = StableDiffusionXLPipeline.from_pretrained(
            model_source,
            torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
            variant="fp16" if self.device == "cuda" else None,
            use_safetensors=True,
            resume_download=True,  # 支持断点续传
        )
        
        # 使用更快的调度器
        self.pipe.scheduler = DPMSolverMultistepScheduler.from_config(
            self.pipe.scheduler.config
        )
        
        # 显存优化
        if self.device == "cuda":
            self.pipe.enable_model_cpu_offload()
            self.pipe.enable_vae_slicing()
            self.pipe.enable_vae_tiling()
        else:
            self.pipe = self.pipe.to(self.device)
        
        # 固定随机种子
        self.generator = torch.Generator(device="cpu").manual_seed(IMAGE_SEED)
        
        print("SDXL 模型加载完成！")
        
    def generate_image(
        self,
        prompt: str,
        output_path: Optional[Path] = None,
        width: int = None,
        height: int = None,
        seed: int = None
    ) -> Image.Image:
        """
        生成单张图像
        
        Args:
            prompt: 图像描述（英文）
            output_path: 保存路径
            width: 图像宽度
            height: 图像高度
            seed: 随机种子
            
        Returns:
            生成的PIL图像
        """
        if self.pipe is None:
            self.load_model()
        
        # 添加风格后缀，锁定水墨画风格
        full_prompt = f"{prompt}, {STYLE_SUFFIX}"
        
        # 使用指定种子或默认种子
        if seed is not None:
            generator = torch.Generator(device="cpu").manual_seed(seed)
        else:
            generator = self.generator
        
        print(f"正在生成图像...")
        print(f"Prompt: {full_prompt[:100]}...")
        
        # 生成图像
        image = self.pipe(
            prompt=full_prompt,
            negative_prompt=NEGATIVE_PROMPT,
            width=width or IMAGE_WIDTH,
            height=height or IMAGE_HEIGHT,
            num_inference_steps=IMAGE_STEPS,
            guidance_scale=IMAGE_GUIDANCE_SCALE,
            generator=generator
        ).images[0]
        
        # 保存图像
        if output_path:
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            image.save(output_path)
            print(f"图像已保存: {output_path}")
        
        return image
    
    def generate_scene_images(
        self,
        scenes: List[dict],
        output_dir: Path = None
    ) -> List[Path]:
        """
        批量生成分镜图像
        
        Args:
            scenes: 分镜列表，每个分镜包含 img_prompt
            output_dir: 输出目录
            
        Returns:
            生成的图像路径列表
        """
        output_dir = Path(output_dir or OUTPUT_DIR / "images")
        output_dir.mkdir(parents=True, exist_ok=True)
        
        image_paths = []
        
        for i, scene in enumerate(scenes):
            scene_id = scene.get("scene_id", i + 1)
            prompt = scene.get("img_prompt", "")
            
            if not prompt:
                print(f"警告：场景 {scene_id} 缺少 img_prompt，跳过")
                continue
            
            output_path = output_dir / f"scene_{scene_id:02d}.png"
            
            print(f"\n{'='*50}")
            print(f"生成场景 {scene_id}/{len(scenes)}")
            print(f"诗句: {scene.get('verse', 'N/A')}")
            
            # 使用相同种子但加入场景偏移，保持整体风格一致但略有变化
            scene_seed = IMAGE_SEED + scene_id
            
            self.generate_image(
                prompt=prompt,
                output_path=output_path,
                seed=scene_seed
            )
            
            image_paths.append(output_path)
        
        print(f"\n所有分镜图像生成完成！共 {len(image_paths)} 张")
        return image_paths
    
    def unload_model(self):
        """释放模型显存"""
        if self.pipe is not None:
            del self.pipe
            self.pipe = None
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
            print("SDXL 模型已释放")


# 测试代码
if __name__ == "__main__":
    generator = ImageGenerator()
    
    test_prompt = (
        "A serene moonlit night scene, ancient Chinese bedroom interior, "
        "soft moonlight streaming through window onto floor, "
        "creating silvery frost-like patches, peaceful atmosphere"
    )
    
    image = generator.generate_image(
        prompt=test_prompt,
        output_path=OUTPUT_DIR / "test_image.png"
    )
    
    generator.unload_model()
