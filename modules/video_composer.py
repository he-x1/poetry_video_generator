# -*- coding: utf-8 -*-
"""
模块四：后期合成 (The "Editor")
使用 MoviePy 进行视频拼接和后期处理
"""

from pathlib import Path
from typing import List, Optional
from moviepy.editor import (
    VideoFileClip, 
    concatenate_videoclips, 
    CompositeVideoClip,
    TextClip,
    ColorClip,
    AudioFileClip
)
from moviepy.video.fx.all import fadein, fadeout
import numpy as np

import sys
sys.path.append("..")
from config import (
    OUTPUT_DIR,
    CROSSFADE_DURATION,
    FINAL_VIDEO_FPS
)


class VideoComposer:
    """AI剪辑师 - 负责视频拼接、转场和后期处理"""
    
    def __init__(self):
        self.clips = []
        
    def load_videos(self, video_paths: List[Path]) -> List[VideoFileClip]:
        """
        加载视频片段
        
        Args:
            video_paths: 视频文件路径列表
            
        Returns:
            VideoFileClip 列表
        """
        self.clips = []
        
        for path in video_paths:
            path = Path(path)
            if not path.exists():
                print(f"警告：视频文件不存在: {path}")
                continue
            
            try:
                clip = VideoFileClip(str(path))
                self.clips.append(clip)
                print(f"已加载: {path.name} (时长: {clip.duration:.2f}秒)")
            except Exception as e:
                print(f"加载视频失败 {path}: {e}")
        
        print(f"共加载 {len(self.clips)} 个视频片段")
        return self.clips
    
    def apply_crossfade(
        self, 
        clips: List[VideoFileClip] = None,
        crossfade_duration: float = None
    ) -> List[VideoFileClip]:
        """
        为视频片段应用交叉淡入淡出效果
        
        Args:
            clips: 视频片段列表
            crossfade_duration: 转场时长
            
        Returns:
            处理后的视频片段列表
        """
        clips = clips or self.clips
        crossfade_duration = crossfade_duration or CROSSFADE_DURATION
        
        if len(clips) < 2:
            return clips
        
        processed_clips = []
        
        for i, clip in enumerate(clips):
            # 第一个片段：只加淡入
            if i == 0:
                clip = clip.fx(fadein, crossfade_duration)
            # 最后一个片段：只加淡出
            elif i == len(clips) - 1:
                clip = clip.fx(fadeout, crossfade_duration)
            # 中间片段：淡入淡出都加
            else:
                clip = clip.fx(fadein, crossfade_duration)
                clip = clip.fx(fadeout, crossfade_duration)
            
            processed_clips.append(clip)
        
        return processed_clips
    
    def add_title_card(
        self,
        title: str,
        author: str = "",
        duration: float = 3.0,
        size: tuple = None
    ) -> VideoFileClip:
        """
        创建标题卡片
        
        Args:
            title: 标题文字
            author: 作者
            duration: 显示时长
            size: 视频尺寸
            
        Returns:
            标题视频片段
        """
        if not size and self.clips:
            size = self.clips[0].size
        else:
            size = size or (1280, 720)
        
        # 创建黑色背景
        bg = ColorClip(size=size, color=(10, 10, 10), duration=duration)
        
        # 创建标题文字
        try:
            title_text = TextClip(
                title,
                fontsize=60,
                color='white',
                font='SimHei',  # 使用黑体（Windows）
                method='caption',
                size=(size[0] - 100, None)
            ).set_position(('center', size[1] // 3)).set_duration(duration)
            
            # 创建作者文字
            if author:
                author_text = TextClip(
                    f"—— {author}",
                    fontsize=36,
                    color='#888888',
                    font='SimSun',
                    method='caption'
                ).set_position(('center', size[1] // 2)).set_duration(duration)
                
                title_card = CompositeVideoClip([bg, title_text, author_text])
            else:
                title_card = CompositeVideoClip([bg, title_text])
            
            # 添加淡入淡出
            title_card = title_card.fx(fadein, 1.0).fx(fadeout, 1.0)
            
            return title_card
            
        except Exception as e:
            print(f"创建标题卡片失败（可能缺少字体）: {e}")
            # 返回纯黑色片段作为备选
            return bg.fx(fadein, 1.0).fx(fadeout, 1.0)
    
    def add_subtitles(
        self,
        clip: VideoFileClip,
        text: str,
        position: str = "bottom"
    ) -> CompositeVideoClip:
        """
        为视频添加字幕
        
        Args:
            clip: 视频片段
            text: 字幕文字
            position: 位置 (top/center/bottom)
            
        Returns:
            带字幕的视频
        """
        try:
            # 创建字幕
            subtitle = TextClip(
                text,
                fontsize=32,
                color='white',
                font='SimHei',
                method='caption',
                size=(clip.size[0] - 100, None),
                stroke_color='black',
                stroke_width=1
            ).set_duration(clip.duration)
            
            # 设置位置
            if position == "bottom":
                subtitle = subtitle.set_position(('center', clip.size[1] - 80))
            elif position == "top":
                subtitle = subtitle.set_position(('center', 50))
            else:
                subtitle = subtitle.set_position('center')
            
            return CompositeVideoClip([clip, subtitle])
            
        except Exception as e:
            print(f"添加字幕失败: {e}")
            return clip
    
    def compose(
        self,
        video_paths: List[Path] = None,
        output_path: Path = None,
        title: str = None,
        author: str = None,
        scenes: List[dict] = None,
        add_subtitles: bool = False
    ) -> Path:
        """
        合成最终视频
        
        Args:
            video_paths: 视频片段路径列表
            output_path: 输出路径
            title: 视频标题
            author: 作者
            scenes: 分镜信息（用于字幕）
            add_subtitles: 是否添加诗句字幕
            
        Returns:
            最终视频路径
        """
        # 加载视频
        if video_paths:
            self.load_videos(video_paths)
        
        if not self.clips:
            raise ValueError("没有可用的视频片段")
        
        # 添加字幕（如果需要）
        if add_subtitles and scenes:
            subtitled_clips = []
            for i, clip in enumerate(self.clips):
                if i < len(scenes):
                    verse = scenes[i].get("verse", "")
                    if verse:
                        clip = self.add_subtitles(clip, verse)
                subtitled_clips.append(clip)
            self.clips = subtitled_clips
        
        # 应用转场效果
        processed_clips = self.apply_crossfade()
        
        # 准备最终片段列表
        final_clips = []
        
        # 添加标题卡片
        if title:
            title_card = self.add_title_card(title, author or "")
            final_clips.append(title_card)
        
        # 添加主体视频
        final_clips.extend(processed_clips)
        
        # 拼接所有片段
        print("正在拼接视频...")
        
        # 使用 compose 方法进行交叉淡入淡出拼接
        if len(final_clips) > 1:
            # 计算每个片段的开始时间（考虑重叠）
            final_video = concatenate_videoclips(
                final_clips, 
                method="compose",
                padding=-CROSSFADE_DURATION  # 负值表示重叠
            )
        else:
            final_video = final_clips[0]
        
        # 设置输出路径
        if output_path is None:
            output_path = OUTPUT_DIR / "final_video.mp4"
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        # 导出视频
        print(f"正在导出最终视频: {output_path}")
        final_video.write_videofile(
            str(output_path),
            fps=FINAL_VIDEO_FPS,
            codec='libx264',
            audio=False,  # 暂不处理音频
            preset='medium',
            threads=4
        )
        
        # 清理资源
        self.cleanup()
        
        print(f"最终视频已保存: {output_path}")
        print(f"视频时长: {final_video.duration:.2f} 秒")
        
        return output_path
    
    def cleanup(self):
        """清理资源"""
        for clip in self.clips:
            try:
                clip.close()
            except:
                pass
        self.clips = []


# 测试代码
if __name__ == "__main__":
    composer = VideoComposer()
    
    # 测试需要先有视频文件
    video_dir = OUTPUT_DIR / "videos"
    
    if video_dir.exists():
        video_files = sorted(video_dir.glob("scene_*.mp4"))
        
        if video_files:
            composer.compose(
                video_paths=video_files,
                output_path=OUTPUT_DIR / "test_final.mp4",
                title="静夜思",
                author="李白"
            )
        else:
            print("没有找到视频文件")
    else:
        print(f"视频目录不存在: {video_dir}")
