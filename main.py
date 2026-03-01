# -*- coding: utf-8 -*-
"""
基于多模态大模型的中国古诗词视频生成系统
主程序入口

使用方法:
    python main.py --poem "静夜思\n李白\n床前明月光，疑是地上霜。举头望明月，低头思故乡。"
    
    或者使用交互模式:
    python main.py --interactive
"""

import argparse
import json
import time
from pathlib import Path
from datetime import datetime

from config import OUTPUT_DIR, DEEPSEEK_API_KEY
from modules import PromptGenerator, ImageGenerator, VideoGenerator, VideoComposer


class PoetryVideoGenerator:
    """古诗词视频生成系统 - 主控制器"""
    
    def __init__(self, api_key: str = None):
        """
        初始化系统
        
        Args:
            api_key: DeepSeek API密钥
        """
        self.api_key = api_key or DEEPSEEK_API_KEY
        
        # 初始化各模块（延迟加载模型）
        self.prompt_generator = PromptGenerator(api_key=self.api_key)
        self.image_generator = ImageGenerator()
        self.video_generator = VideoGenerator()
        self.video_composer = VideoComposer()
        
        # 运行时数据
        self.script = None
        self.image_paths = []
        self.video_paths = []
        self.output_dir = None
        
    def generate(
        self,
        poem_text: str,
        output_name: str = None,
        add_subtitles: bool = True,
        skip_existing: bool = False
    ) -> Path:
        """
        从古诗词生成视频的完整流程
        
        Args:
            poem_text: 古诗词文本
            output_name: 输出文件名（不含扩展名）
            add_subtitles: 是否添加诗句字幕
            skip_existing: 是否跳过已存在的文件
            
        Returns:
            最终视频路径
        """
        start_time = time.time()
        
        # 创建本次任务的输出目录
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.output_dir = OUTPUT_DIR / f"task_{timestamp}"
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        print("=" * 60)
        print("🎬 古诗词视频生成系统启动")
        print("=" * 60)
        print(f"\n📝 输入诗词:\n{poem_text}")
        print(f"\n📁 输出目录: {self.output_dir}")
        
        try:
            # 阶段1: 语义理解与分镜设计
            print("\n" + "=" * 60)
            print("🧠 阶段1: 语义理解与分镜设计 (DeepSeek)")
            print("=" * 60)
            
            self.script = self.prompt_generator.analyze_poem(poem_text)
            
            # 保存分镜脚本
            script_path = self.output_dir / "script.json"
            with open(script_path, "w", encoding="utf-8") as f:
                json.dump(self.script, f, ensure_ascii=False, indent=2)
            print(f"✅ 分镜脚本已保存: {script_path}")
            
            # 打印分镜概览
            print(f"\n📋 分镜概览:")
            print(f"   标题: {self.script.get('title', 'N/A')}")
            print(f"   作者: {self.script.get('author', 'N/A')}")
            print(f"   场景数: {len(self.script.get('scenes', []))}")
            
            for scene in self.script.get("scenes", []):
                print(f"\n   场景 {scene['scene_id']}: {scene.get('verse', '')}")
                print(f"   情感: {scene.get('mood', 'N/A')}")
            
            # 阶段2: 图像生成
            print("\n" + "=" * 60)
            print("🎨 阶段2: 风格化图像生成 (SDXL)")
            print("=" * 60)
            
            image_dir = self.output_dir / "images"
            self.image_paths = self.image_generator.generate_scene_images(
                scenes=self.script["scenes"],
                output_dir=image_dir
            )
            
            # 释放SDXL显存
            self.image_generator.unload_model()
            
            # 阶段3: 视频生成
            print("\n" + "=" * 60)
            print("🎬 阶段3: 图生视频动画 (CogVideoX)")
            print("=" * 60)
            
            video_dir = self.output_dir / "videos"
            self.video_paths = self.video_generator.generate_scene_videos(
                scenes=self.script["scenes"],
                image_dir=image_dir,
                output_dir=video_dir
            )
            
            # 释放CogVideoX显存
            self.video_generator.unload_model()
            
            # 阶段4: 后期合成
            print("\n" + "=" * 60)
            print("✂️ 阶段4: 后期合成 (MoviePy)")
            print("=" * 60)
            
            output_name = output_name or self.script.get("title", "output")
            final_path = self.output_dir / f"{output_name}.mp4"
            
            final_video = self.video_composer.compose(
                video_paths=self.video_paths,
                output_path=final_path,
                title=self.script.get("title"),
                author=self.script.get("author"),
                scenes=self.script.get("scenes") if add_subtitles else None,
                add_subtitles=add_subtitles
            )
            
            # 完成
            elapsed_time = time.time() - start_time
            
            print("\n" + "=" * 60)
            print("🎉 视频生成完成!")
            print("=" * 60)
            print(f"📹 最终视频: {final_video}")
            print(f"⏱️ 总耗时: {elapsed_time/60:.1f} 分钟")
            print(f"📁 所有文件保存在: {self.output_dir}")
            
            return final_video
            
        except Exception as e:
            print(f"\n❌ 生成过程中出错: {e}")
            import traceback
            traceback.print_exc()
            raise
    
    def generate_images_only(self, poem_text: str) -> list:
        """仅生成分镜图像（用于测试）"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.output_dir = OUTPUT_DIR / f"task_{timestamp}"
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # 生成分镜脚本
        self.script = self.prompt_generator.analyze_poem(poem_text)
        
        # 保存脚本
        script_path = self.output_dir / "script.json"
        with open(script_path, "w", encoding="utf-8") as f:
            json.dump(self.script, f, ensure_ascii=False, indent=2)
        
        # 生成图像
        image_dir = self.output_dir / "images"
        self.image_paths = self.image_generator.generate_scene_images(
            scenes=self.script["scenes"],
            output_dir=image_dir
        )
        
        self.image_generator.unload_model()
        
        return self.image_paths


def interactive_mode():
    """交互模式"""
    print("\n" + "=" * 60)
    print("🎬 古诗词视频生成系统 - 交互模式")
    print("=" * 60)
    print("\n请输入古诗词（包含标题、作者和内容）")
    print("输入完成后，请输入空行结束：\n")
    
    lines = []
    while True:
        line = input()
        if line == "":
            break
        lines.append(line)
    
    if not lines:
        print("未输入任何内容，退出程序")
        return
    
    poem_text = "\n".join(lines)
    
    # 创建生成器并运行
    generator = PoetryVideoGenerator()
    generator.generate(poem_text)


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="基于多模态大模型的中国古诗词视频生成系统"
    )
    
    parser.add_argument(
        "--poem", "-p",
        type=str,
        help="古诗词文本（包含标题、作者和内容，用\\n分隔）"
    )
    
    parser.add_argument(
        "--interactive", "-i",
        action="store_true",
        help="使用交互模式输入诗词"
    )
    
    parser.add_argument(
        "--api-key", "-k",
        type=str,
        help="DeepSeek API密钥"
    )
    
    parser.add_argument(
        "--output", "-o",
        type=str,
        help="输出文件名（不含扩展名）"
    )
    
    parser.add_argument(
        "--no-subtitles",
        action="store_true",
        help="不添加诗句字幕"
    )
    
    parser.add_argument(
        "--images-only",
        action="store_true",
        help="仅生成分镜图像（用于测试）"
    )
    
    args = parser.parse_args()
    
    # 交互模式
    if args.interactive:
        interactive_mode()
        return
    
    # 命令行模式
    if not args.poem:
        # 使用示例诗词
        print("未指定诗词，使用示例：《静夜思》")
        args.poem = """静夜思
李白

床前明月光，
疑是地上霜。
举头望明月，
低头思故乡。"""
    
    # 处理转义字符
    poem_text = args.poem.replace("\\n", "\n")
    
    # 创建生成器
    generator = PoetryVideoGenerator(api_key=args.api_key)
    
    if args.images_only:
        # 仅生成图像
        generator.generate_images_only(poem_text)
    else:
        # 完整流程
        generator.generate(
            poem_text=poem_text,
            output_name=args.output,
            add_subtitles=not args.no_subtitles
        )


if __name__ == "__main__":
    main()
