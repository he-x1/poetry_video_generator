# -*- coding: utf-8 -*-
"""
模块三：图生视频动画 (The "Animator")
使用 CogVideoX-5b-I2V 将静态图转为动态视频
"""

import os
# 设置 HuggingFace 镜像（必须在导入 diffusers 之前设置）
os.environ['HF_ENDPOINT'] = os.getenv('HF_ENDPOINT', 'https://hf-mirror.com')

import torch
from pathlib import Path
from typing import Optional, List, Union
from PIL import Image
from diffusers import CogVideoXImageToVideoPipeline
from diffusers.utils import export_to_video

import sys
sys.path.append("..")
from config import (
    COGVIDEO_MODEL_ID,
    VIDEO_NUM_FRAMES, VIDEO_FPS,
    VIDEO_GUIDANCE_SCALE, VIDEO_NUM_INFERENCE_STEPS,
    OUTPUT_DIR
)


class VideoGenerator:
    """AI摄影师 - 负责将静态图转化为动态视频"""
    
    def __init__(self, model_id: str = None, device: str = None, local_model_path: str = None):
        self.model_id = model_id or COGVIDEO_MODEL_ID
        self.local_model_path = local_model_path  # 本地模型路径（优先使用）
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.pipe = None
        
    def load_model(self):
        """加载CogVideoX模型"""
        # 优先使用本地路径
        model_source = self.local_model_path or self.model_id
        print(f"正在加载 CogVideoX 模型: {model_source}")
        print(f"使用设备: {self.device}")
        
        # 加载 Image-to-Video 模型
        self.pipe = CogVideoXImageToVideoPipeline.from_pretrained(
            model_source,
            torch_dtype=torch.bfloat16 if self.device == "cuda" else torch.float32,
            resume_download=True,  # 支持断点续传
        )
        
        # 显存优化策略
        if self.device == "cuda":
            # CPU Offload 允许在24GB显存上运行
            self.pipe.enable_model_cpu_offload()
            # VAE切片减少显存占用
            self.pipe.vae.enable_slicing()
            self.pipe.vae.enable_tiling()
        
        print("CogVideoX 模型加载完成！")
    
    def generate_video(
        self,
        image: Union[str, Path, Image.Image],
        prompt: str,
        output_path: Optional[Path] = None,
        num_frames: int = None,
        fps: int = None
    ) -> Path:
        """
        从图像生成视频
        
        Args:
            image: 输入图像（路径或PIL图像）
            prompt: 视频动作描述（英文）
            output_path: 输出视频路径
            num_frames: 生成帧数
            fps: 输出帧率
            
        Returns:
            生成的视频路径
        """
        if self.pipe is None:
            self.load_model()
        
        # 加载图像
        if isinstance(image, (str, Path)):
            image = Image.open(image).convert("RGB")
        
        # 调整图像尺寸到模型要求（CogVideoX 需要特定尺寸）
        target_width, target_height = 720, 480
        image = image.resize((target_width, target_height), Image.Resampling.LANCZOS)
        
        num_frames = num_frames or VIDEO_NUM_FRAMES
        fps = fps or VIDEO_FPS
        
        print(f"正在生成视频...")
        print(f"Prompt: {prompt[:100]}...")
        
        # 生成视频帧
        video_frames = self.pipe(
            image=image,
            prompt=prompt,
            num_frames=num_frames,
            guidance_scale=VIDEO_GUIDANCE_SCALE,
            num_inference_steps=VIDEO_NUM_INFERENCE_STEPS,
            generator=torch.Generator(device="cpu").manual_seed(42)
        ).frames[0]
        
        # 导出视频
        if output_path is None:
            output_path = OUTPUT_DIR / "temp" / "output.mp4"
        
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        export_to_video(video_frames, str(output_path), fps=fps)
        print(f"视频已保存: {output_path}")
        
        return output_path
    
    def generate_scene_videos(
        self,
        scenes: List[dict],
        image_dir: Path,
        output_dir: Path = None
    ) -> List[Path]:
        """
        批量生成分镜视频
        
        Args:
            scenes: 分镜列表，每个分镜包含 vid_prompt
            image_dir: 分镜图像目录
            output_dir: 输出目录
            
        Returns:
            生成的视频路径列表
        """
        output_dir = Path(output_dir or OUTPUT_DIR / "videos")
        output_dir.mkdir(parents=True, exist_ok=True)
        image_dir = Path(image_dir)
        
        video_paths = []
        
        for i, scene in enumerate(scenes):
            scene_id = scene.get("scene_id", i + 1)
            prompt = scene.get("vid_prompt", scene.get("img_prompt", ""))
            
            # 查找对应的图像
            image_path = image_dir / f"scene_{scene_id:02d}.png"
            if not image_path.exists():
                print(f"警告：找不到场景 {scene_id} 的图像: {image_path}")
                continue
            
            output_path = output_dir / f"scene_{scene_id:02d}.mp4"
            
            print(f"\n{'='*50}")
            print(f"生成视频 {scene_id}/{len(scenes)}")
            print(f"诗句: {scene.get('verse', 'N/A')}")
            
            self.generate_video(
                image=image_path,
                prompt=prompt,
                output_path=output_path
            )
            
            video_paths.append(output_path)
        
        print(f"\n所有分镜视频生成完成！共 {len(video_paths)} 个")
        return video_paths
    
    def unload_model(self):
        """释放模型显存"""
        if self.pipe is not None:
            del self.pipe
            self.pipe = None
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
            print("CogVideoX 模型已释放")


# 测试代码
if __name__ == "__main__":
    generator = VideoGenerator()
    
    test_image_path = OUTPUT_DIR / "images" / "scene_01.png"
    
    if test_image_path.exists():
        generator.generate_video(
            image=test_image_path,
            prompt="Gentle moonlight slowly moving across the floor, soft shadows shifting, peaceful night atmosphere, slow pan right",
            output_path=OUTPUT_DIR / "videos" / "test_video.mp4"
        )
    else:
        print(f"测试图像不存在: {test_image_path}")
    
    generator.unload_model()
