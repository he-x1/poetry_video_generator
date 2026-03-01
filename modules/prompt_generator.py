# -*- coding: utf-8 -*-
"""
模块一：语义理解与分镜设计 (The "Brain")
使用 DeepSeek-V3 进行古诗词理解和Prompt生成
"""

import json
import re
from typing import List, Dict, Optional
from openai import OpenAI

import sys
sys.path.append("..")
from config import DEEPSEEK_API_KEY, DEEPSEEK_BASE_URL


class PromptGenerator:
    """AI导演 - 负责理解古诗词并生成分镜脚本"""
    
    def __init__(self, api_key: str = None):
        self.client = OpenAI(
            api_key=api_key or DEEPSEEK_API_KEY,
            base_url=DEEPSEEK_BASE_URL
        )
        
        self.system_prompt = """你是一位专业的中国古典诗词视觉导演和分镜师。
你的任务是将中国古诗词转化为电影级别的视觉分镜脚本。

## 核心原则：
1. **意象转化**：将抽象的诗词意象转化为具体的视觉画面，不要字面翻译
   - 例如："疑是银河落九天" → 描述壮观的瀑布从高山倾泻而下的画面
   - 例如："举头望明月" → 描述人物仰望夜空中皎洁明月的远景画面

2. **视觉约束**：
   - 始终采用远景或中远景构图，避免人物特写
   - 画面风格统一为中国传统水墨画风格
   - 色调以淡雅、素净为主
   - 强调意境和氛围，而非细节刻画

3. **电影感**：
   - 每个分镜要有明确的镜头运动指示
   - 画面之间要有叙事逻辑和情感递进
   - 注重光影和氛围的营造

## 输出格式要求：
请严格按照以下JSON格式输出，不要添加任何额外内容：
```json
{
  "title": "诗词标题",
  "author": "作者",
  "total_scenes": 场景数量,
  "scenes": [
    {
      "scene_id": 1,
      "verse": "对应的诗句原文",
      "img_prompt": "用于图像生成的英文描述，详细描述画面内容、构图、光影、氛围",
      "vid_prompt": "用于视频生成的英文描述，描述镜头运动和画面中的动态元素",
      "mood": "这一幕的情感基调",
      "duration": 6
    }
  ]
}
```

## 注意事项：
- img_prompt 和 vid_prompt 必须是英文
- img_prompt 应该详细描述静态画面的所有视觉元素
- vid_prompt 应该描述镜头如何移动（如 Pan up, Zoom out, Dolly in）以及画面中什么在动（如云彩流动、水波荡漾）
- 每首诗通常分为4-8个分镜，根据诗句结构灵活调整
- duration 固定为6秒（模型限制）
"""

    def analyze_poem(self, poem_text: str) -> Dict:
        """
        分析古诗词，生成分镜脚本
        
        Args:
            poem_text: 古诗词原文，包含标题、作者和内容
            
        Returns:
            包含分镜信息的字典
        """
        try:
            response = self.client.chat.completions.create(
                model="deepseek-chat",
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": f"请为以下古诗词创作电影级分镜脚本：\n\n{poem_text}"}
                ],
                temperature=0.7,
                max_tokens=4096
            )
            
            content = response.choices[0].message.content
            
            # 提取JSON内容
            json_match = re.search(r'\{[\s\S]*\}', content)
            if json_match:
                result = json.loads(json_match.group())
                return self._validate_and_enhance(result)
            else:
                raise ValueError("无法从响应中提取JSON格式的分镜脚本")
                
        except json.JSONDecodeError as e:
            print(f"JSON解析错误: {e}")
            print(f"原始响应: {content}")
            raise
        except Exception as e:
            print(f"生成分镜脚本时出错: {e}")
            raise
    
    def _validate_and_enhance(self, script: Dict) -> Dict:
        """验证并增强分镜脚本"""
        required_fields = ["title", "scenes"]
        for field in required_fields:
            if field not in script:
                raise ValueError(f"分镜脚本缺少必要字段: {field}")
        
        for i, scene in enumerate(script["scenes"]):
            # 确保必要字段存在
            if "img_prompt" not in scene:
                raise ValueError(f"场景 {i+1} 缺少 img_prompt")
            if "vid_prompt" not in scene:
                scene["vid_prompt"] = scene["img_prompt"] + ", gentle camera movement"
            
            # 确保场景ID正确
            scene["scene_id"] = i + 1
            
            # 确保时长设置
            if "duration" not in scene:
                scene["duration"] = 6
                
        return script
    
    def generate_single_prompt(self, verse: str, context: str = "") -> Dict:
        """
        为单句诗词生成提示词
        
        Args:
            verse: 单句诗词
            context: 上下文信息（整首诗的内容，用于理解语境）
            
        Returns:
            包含 img_prompt 和 vid_prompt 的字典
        """
        prompt = f"""请为以下诗句生成视觉描述：

诗句：{verse}
{"上下文：" + context if context else ""}

请直接输出JSON格式：
{{"img_prompt": "英文图像描述", "vid_prompt": "英文视频描述"}}
"""
        
        response = self.client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=1024
        )
        
        content = response.choices[0].message.content
        json_match = re.search(r'\{[\s\S]*?\}', content)
        if json_match:
            return json.loads(json_match.group())
        raise ValueError("无法解析提示词响应")


# 测试代码
if __name__ == "__main__":
    generator = PromptGenerator()
    
    test_poem = """
    静夜思
    李白
    
    床前明月光，
    疑是地上霜。
    举头望明月，
    低头思故乡。
    """
    
    result = generator.analyze_poem(test_poem)
    print(json.dumps(result, ensure_ascii=False, indent=2))
