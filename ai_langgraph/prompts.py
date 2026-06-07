CONTENT_UNDERSTANDING_PROMPT = """
请仔细阅读以下文档内容，理解文档的核心主题、人物和故事情节：

{document_content}

请输出以下内容：
1. 文档类型（小说、故事、教程、科普等）
2. 核心主题
3. 主要人物（如有）
4. 核心情节概要（不超过 300 字）
"""

PLOT_GENERATOR_PROMPT = """
基于以下文档理解，生成一个适合 30-60 秒竖屏短视频的短剧剧情大纲：

文档理解：
{content_understanding}

请按以下格式输出：
1. 短剧标题
2. 角色介绍
3. 分场景剧情描述（3-5个场景）
"""

STORYBOARD_STRUCTURER_PROMPT = """
基于以下剧情，生成一个简短的分镜脚本。

剧情：
{plot}

请生成3个场景的分镜脚本，每个场景约15秒，总时长约45秒。
"""
