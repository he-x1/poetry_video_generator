#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
模型预下载工具

使用方法:
    # 使用 hf-mirror（推荐国内用户）
    python download_models.py --model sdxl
    
    # 使用 ModelScope 镜像
    python download_models.py --model sdxl --mirror modelscope
    
    # 下载所有模型
    python download_models.py --model all
"""

import os
import sys
import argparse


def download_sdxl_hfmirror():
    """使用 hf-mirror.com 下载 SDXL"""
    os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'
    
    import torch
    from diffusers import StableDiffusionXLPipeline
    
    print("="*60)
    print("使用 hf-mirror.com 镜像下载 SDXL 模型")
    print("="*60)
    
    try:
        pipe = StableDiffusionXLPipeline.from_pretrained(
            "stabilityai/stable-diffusion-xl-base-1.0",
            torch_dtype=torch.float16,
            variant="fp16",
            use_safetensors=True,
            resume_download=True,
        )
        print("\n✅ SDXL 模型下载成功！")
        del pipe
        return True
    except Exception as e:
        print(f"\n❌ 下载失败: {e}")
        return False


def download_sdxl_modelscope():
    """使用 ModelScope 镜像下载 SDXL"""
    try:
        from modelscope import snapshot_download
    except ImportError:
        print("请先安装 modelscope: pip install modelscope")
        return False
    
    print("="*60)
    print("使用 ModelScope 镜像下载 SDXL 模型")
    print("="*60)
    
    try:
        # ModelScope 上的 SDXL 模型
        model_dir = snapshot_download(
            'AI-ModelScope/stable-diffusion-xl-base-1.0',
            cache_dir=os.path.expanduser('~/.cache/modelscope')
        )
        print(f"\n✅ SDXL 模型下载成功！")
        print(f"模型路径: {model_dir}")
        print("\n使用时设置 local_model_path 参数:")
        print(f'  generator = ImageGenerator(local_model_path="{model_dir}")')
        return True
    except Exception as e:
        print(f"\n❌ 下载失败: {e}")
        return False


def download_cogvideo():
    """下载 CogVideoX 模型"""
    os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'
    
    print("="*60)
    print("下载 CogVideoX-5b-I2V 模型")
    print("="*60)
    
    try:
        from diffusers import CogVideoXImageToVideoPipeline
        import torch
        
        pipe = CogVideoXImageToVideoPipeline.from_pretrained(
            "THUDM/CogVideoX-5b-I2V",
            torch_dtype=torch.bfloat16,
            resume_download=True,
        )
        print("\n✅ CogVideoX 模型下载成功！")
        del pipe
        return True
    except Exception as e:
        print(f"\n❌ 下载失败: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(description='预下载模型')
    parser.add_argument('--model', type=str, default='sdxl',
                       choices=['sdxl', 'cogvideo', 'all'],
                       help='要下载的模型')
    parser.add_argument('--mirror', type=str, default='hf-mirror',
                       choices=['hf-mirror', 'modelscope'],
                       help='使用的镜像源')
    
    args = parser.parse_args()
    
    success = True
    
    if args.model in ['sdxl', 'all']:
        if args.mirror == 'modelscope':
            success = download_sdxl_modelscope() and success
        else:
            success = download_sdxl_hfmirror() and success
    
    if args.model in ['cogvideo', 'all']:
        success = download_cogvideo() and success
    
    if success:
        print("\n" + "="*60)
        print("✅ 所有模型下载完成！现在可以运行 main.py")
        print("="*60)
    
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
