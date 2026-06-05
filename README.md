# DocToShortVideo 🎬

AI 驱动的文档转短视频生成系统 - 将 PDF/DOCX/TXT 文档自动转换为精美的竖屏短视频

[English](README.md) | 简体中文

---

## 项目简介

**Doc2Drama** 是一套全链路自动化 AI 短剧生成智能体系统，基于 LangGraph 搭建多节点智能体工作流，结合 FastAPI 后端服务 + Streamlit 精美可视化前端，实现 **PDF/DOCX/TXT 文档上传 → 文本智能拆分 → 内容提炼 → 短剧剧本创作 → 标准化分镜脚本生成 → 自动产出 HyperFrames 动画 HTML → 一键渲染竖屏 MP4 短视频** 全流程无人值守自动化。

用户仅需上传科普、故事、文案类文档，系统依托大模型完成从原始文稿到成片短剧的全链路 AI 创作，依托 HyperFrames 网页动画渲染引擎自动生成 1080×1920 竖屏短视频，自带画面动画、台词字幕，无需剪辑软件、无需人工拆分脚本与制作画面，落地文档快速变现、知识科普短视频批量生产、自媒体内容自动化量产场景。

## ✨ 核心特性

- **📄 多格式支持** - 支持 PDF、DOCX、TXT 等主流文档格式
- **🧠 AI 智能解析** - 深度理解文档内容，提取关键信息和结构
- **✍️ 自动剧本生成** - AI 根据内容生成紧凑、有吸引力的短剧剧本
- **🎬 专业分镜设计** - 自动生成包含场景、字幕、动画的分镜脚本
- **🎨 精美视觉效果** - 支持淡入、滑动、缩放、打字机等动画效果
- **📱 竖屏优化输出** - 输出 1080×1920 竖屏格式，适配短视频平台
- **⚡ 实时进度追踪** - 全流程进度实时展示，状态一目了然
- **🌙 深浅主题切换** - 支持深色/浅色模式，美观大方

## 🏗️ 系统架构

```
┌──────────────────────────────────────────────────────────────────────┐
│                           用户界面层                                   │
│                   Streamlit 前端 (Port: 8501)                        │
│    ┌────────────┐   ┌────────────┐   ┌────────────┐   ┌───────────┐ │
│    │ 文件上传   │   │  进度追踪  │   │  视频预览  │   │  下载按钮 │ │
│    └────────────┘   └────────────┘   └────────────┘   └───────────┘ │
└──────────────────────────────────────────────────────────────────────┘
                                    │ HTTP/REST
                                    ↓
┌──────────────────────────────────────────────────────────────────────┐
│                           API 网关层                                  │
│                    FastAPI 后端 (Port: 8000)                         │
│    ┌────────────┐   ┌────────────┐   ┌────────────────────────────┐ │
│    │ /upload    │   │ /status    │   │ /download                  │ │
│    └────────────┘   └────────────┘   └────────────────────────────┘ │
└──────────────────────────────────────────────────────────────────────┘
                                    │
                                    ↓
┌──────────────────────────────────────────────────────────────────────┐
│                          LangGraph 工作流层                           │
│                                                                      │
│    ┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────────┐ │
│    │ 1.文档   │ → │ 2.清洗   │ → │ 3.内容   │ → │ 4.剧情      │ │
│    │ 加载     │    │ 切分     │    │ 理解     │    │ 生成         │ │
│    └──────────┘    └──────────┘    └──────────┘    └──────────────┘ │
│        ↓                                                      │     │
│    ┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────────┐ │
│    │ 8.最终   │ ← │ 7.视频   │ ← │ 6.HTML   │ ← │ 5.分镜      │ │
│    │ 输出     │    │ 渲染     │    │ 生成     │    │ 脚本         │ │
│    └──────────┘    └──────────┘    └──────────┘    └──────────────┘ │
└──────────────────────────────────────────────────────────────────────┘
                                    │
                                    ↓
┌──────────────────────────────────────────────────────────────────────┐
│                           渲染引擎层                                  │
│                    HyperFrames (HTML → MP4)                          │
└──────────────────────────────────────────────────────────────────────┘
                                    │
                                    ↓
┌──────────────────────────────────────────────────────────────────────┐
│                           模型服务层                                  │
│    ┌────────────────────────────┐  ┌────────────────────────────┐  │
│    │   DeepSeek (文字生成)       │  │   Minmax (视频内容生成)     │  │
│    │   - 内容理解                │  │   - 剧情生成                │  │
│    │   - 信息提取                │  │   - 分镜脚本                │  │
│    └────────────────────────────┘  └────────────────────────────┘  │
└──────────────────────────────────────────────────────────────────────┘
```

## 📋 工作流程详解

### 8 个智能节点

| 节点 | 名称 | 职责 | 模型 | 进度 |
|------|------|------|------|------|
| 1 | 文档加载 | 读取 PDF/DOCX/TXT 文件，提取原始文本 | - | 12% |
| 2 | 文档清洗切分 | 去除噪声字符，按语义智能切分 | - | 13% |
| 3 | 内容理解 | AI 深度分析，提取标题、要点、人物、事件 | DeepSeek | 12% |
| 4 | 剧情生成 | 将内容改编成紧凑的短视频剧本 | Minmax | 13% |
| 5 | 分镜脚本 | 生成详细的分镜脚本，包含场景、字幕、动画 | Minmax | 12% |
| 6 | HTML 生成 | 生成 HyperFrames 动画模板 | - | 13% |
| 7 | 视频渲染 | 将 HTML 动画渲染为 MP4 视频 | - | 12% |
| 8 | 最终输出 | 打包结果，保存视频，更新任务状态 | - | 13% |

### 视频生成流程

```
文档输入 → 智能解析 → 内容理解 → 剧本创作 → 分镜设计 → 动画渲染 → 视频输出
    ↓         ↓          ↓          ↓          ↓          ↓         ↓
  PDF等    文本提取    关键信息    剧情大纲    场景描述    HTML动画   MP4视频
  格式                 提取                                    渲染
```

## 🛠️ 技术栈

| 类别 | 技术 | 版本 | 说明 |
|------|------|------|------|
| **前端框架** | Streamlit | 1.32 | 现代化 Python Web 界面 |
| **后端框架** | FastAPI | 0.110 | 高性能 REST API |
| **工作流编排** | LangGraph | 0.1 | 智能体工作流 |
| **文档解析** | PyPDF2 | 3.0 | PDF 文件处理 |
| **文档解析** | python-docx | 1.1 | Word 文件处理 |
| **HTTP 客户端** | httpx | 0.27 | 异步 API 调用 |
| **环境配置** | pydantic-settings | 2.2 | 配置管理 |
| **视频渲染** | HyperFrames | latest | HTML → MP4 |
| **文字模型** | DeepSeek | - | 内容理解和分析 |
| **视频模型** | Minmax | - | 剧情和分镜生成 |

## 💻 环境要求

### 硬件要求

| 资源 | 最低配置 | 推荐配置 | 说明 |
|------|----------|----------|------|
| **CPU** | 2 核 | 4 核+ | 处理文档解析和 API 调用 |
| **内存** | 4 GB | 8 GB+ | 保障流畅运行 |
| **GPU** | ❌ 不需要 | - | 所有模型为云端 API |
| **存储** | 10 GB | 20 GB+ | 用于临时文件和视频输出 |
| **网络** | 稳定网络 | 高速网络 | 必须能访问 DeepSeek/Minmax API |

### 软件要求

- **操作系统**: Windows 10+ / macOS 10.14+ / Linux (Ubuntu 20.04+)
- **Python**: 3.11 或更高版本
- **Node.js**: 18+ (用于 HyperFrames CLI)
- **浏览器**: Chromium (HyperFrames 渲染依赖)

## 🚀 快速开始

### 1. 克隆项目

```bash
git clone https://github.com/your-repo/DocToShortVideo.git
cd DocToShortVideo
```

### 2. 创建虚拟环境

```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows
venv\Scripts\activate

# Linux / macOS
source venv/bin/activate
```

### 3. 安装 Python 依赖

```bash
pip install -r requirements.txt
```

### 4. 安装 HyperFrames CLI

```bash
# 全局安装 HyperFrames
npm install -g hyperframes

# 验证安装
hyperframes --version
```

### 5. 配置环境变量

创建 `.env` 文件：

```env
# 项目配置
PROJECT_NAME=DocToShortVideo
PROJECT_VERSION=1.0.0

# API 服务配置
API_HOST=0.0.0.0
API_PORT=8000
STREAMLIT_PORT=8501

# LLM 模型配置
LLM_PROVIDER=deepseek

# DeepSeek API (用于内容理解和分析)
DEEPSEEK_API_KEY=your_deepseek_api_key_here
DEEPSEEK_API_URL=https://api.deepseek.com/v1/chat/completions

# Minmax API (用于剧情和分镜生成)
MINMAX_API_KEY=your_minmax_api_key_here
MINMAX_API_URL=https://api.minmax.chat/v1/chat/completions

# HyperFrames 配置
HYPERFRAMES_CLI_PATH=hyperframes
```

### 6. 获取 API 密钥

#### DeepSeek API

1. 访问 [DeepSeek Platform](https://platform.deepseek.com/)
2. 注册并登录账号
3. 在控制台创建 API Key
4. 将密钥填入 `DEEPSEEK_API_KEY`

#### Minmax API

1. 访问 [Minmax Platform](https://api.minmax.chat/)
2. 注册并登录开发者账号
3. 创建项目并获取 API Key
4. 将密钥填入 `MINMAX_API_KEY`

### 7. 启动服务

#### 方式一：分别启动（推荐开发模式）

```bash
# 终端 1: 启动 FastAPI 后端
cd fastapi
uvicorn main:app --host 0.0.0.0 --port 8000 --reload

# 终端 2: 启动 Streamlit 前端
cd streamlit
streamlit run app.py --server.port 8501
```

#### 方式二：使用启动脚本

创建 `start.sh` (Linux/macOS):

```bash
#!/bin/bash

# 启动后端
cd fastapi
uvicorn main:app --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!

# 等待后端启动
sleep 3

# 启动前端
cd ../streamlit
streamlit run app.py --server.port 8501 &

# 捕获终止信号
trap "kill $BACKEND_PID" EXIT
```

创建 `start.bat` (Windows):

```batch
@echo off
start cmd /k "cd fastapi && uvicorn main:app --host 0.0.0.0 --port 8000 --reload"
timeout /t 3
start cmd /k "cd streamlit && streamlit run app.py --server.port 8501"
```

### 8. 访问应用

启动成功后，打开浏览器访问：

- **前端界面**: http://localhost:8501
- **API 文档**: http://localhost:8000/docs

## 📖 使用指南

### 基本使用流程

1. **打开应用** - 访问 http://localhost:8501
2. **上传文档** - 点击上传按钮，选择 PDF/DOCX/TXT 文件
3. **查看文件信息** - 可展开查看文件名、大小、类型
4. **生成视频** - 点击"开始生成视频"按钮
5. **等待处理** - 查看实时进度和状态
6. **预览下载** - 视频生成完成后预览并下载

### API 调用示例

#### 1. 上传文档

```bash
curl -X POST "http://localhost:8000/documents/upload" \
  -H "accept: application/json" \
  -F "file=@document.pdf"
```

响应：

```json
{
  "task_id": "task_a1b2c3d4_1712345678",
  "status": "pending",
  "message": "文档上传成功，任务已创建"
}
```

#### 2. 查询任务状态

```bash
curl -X GET "http://localhost:8000/tasks/task_a1b2c3d4_1712345678/status"
```

响应：

```json
{
  "task_id": "task_a1b2c3d4_1712345678",
  "status": "processing",
  "progress": 50,
  "message": "短剧剧情生成完成",
  "video_path": null,
  "error": null
}
```

#### 3. 下载视频

```bash
curl -X GET "http://localhost:8000/videos/task_a1b2c3d4_1712345678/download" \
  -o video.mp4
```

#### Python SDK 示例

```python
import requests

# 上传文档
with open("document.pdf", "rb") as f:
    response = requests.post(
        "http://localhost:8000/documents/upload",
        files={"file": f}
    )
task_id = response.json()["task_id"]

# 轮询状态
import time
while True:
    status = requests.get(f"http://localhost:8000/tasks/{task_id}/status").json()
    print(f"进度: {status['progress']}% - {status['message']}")
    if status["status"] in ["completed", "failed"]:
        break
    time.sleep(2)

# 下载视频
if status["status"] == "completed":
    video = requests.get(f"http://localhost:8000/videos/{task_id}/download")
    with open("output.mp4", "wb") as f:
        f.write(video.content)
```

## 📁 项目结构

```
DocToShortVideo/
├── common/                          # 公共模块
│   ├── __init__.py
│   ├── config.py                    # 配置管理 (Settings, get_llm_config)
│   ├── utils.py                     # 工具函数 (generate_task_id, save_task_data)
│   └── llm_providers.py             # LLM 提供商封装 (LLMProvider)
│
├── langgraph/                       # LangGraph 工作流
│   ├── __init__.py
│   ├── schemas.py                   # 数据结构 (WorkflowState, StoryboardScript, etc.)
│   ├── workflow.py                  # 工作流组装 (DocToShortVideoWorkflow)
│   └── nodes/                       # 8 个工作流节点
│       ├── __init__.py
│       ├── document_loader.py        # 节点1: 文档加载
│       ├── document_cleaner.py      # 节点2: 文档清洗切分
│       ├── content_analyzer.py      # 节点3: 内容理解 (DeepSeek)
│       ├── plot_generator.py        # 节点4: 剧情生成 (Minmax)
│       ├── script_structurer.py     # 节点5: 分镜脚本 (Minmax)
│       ├── html_generator.py        # 节点6: HTML 生成
│       ├── video_renderer.py        # 节点7: 视频渲染
│       └── final_output.py          # 节点8: 最终输出
│
├── fastapi/                         # FastAPI 后端
│   ├── __init__.py
│   ├── main.py                      # 应用入口 (app, CORS, routers)
│   ├── schemas.py                   # API 数据模型
│   ├── services/                    # 业务服务层
│   │   ├── __init__.py
│   │   ├── document_service.py      # 文档处理服务
│   │   └── task_service.py          # 任务管理服务
│   └── routers/                    # API 路由
│       ├── __init__.py
│       ├── documents.py            # /documents 路由
│       ├── tasks.py                # /tasks 路由
│       └── videos.py               # /videos 路由
│
├── streamlit/                       # Streamlit 前端
│   ├── __init__.py
│   ├── app.py                      # 主应用 (UI, 状态管理)
│   ├── utils.py                    # 前端工具函数
│   └── components/                 # UI 组件
│       ├── __init__.py
│       ├── file_uploader.py        # 文件上传组件
│       ├── progress_bar.py         # 进度条组件
│       └── video_player.py         # 视频播放器组件
│
├── templates/                      # HTML 模板目录
├── output/                         # 输出目录
│   ├── tasks/                      # 任务数据 (JSON)
│   └── videos/                     # 生成的视频 (MP4)
│
├── .env                            # 环境变量配置
├── .gitignore                      # Git 忽略规则
├── requirements.txt                # Python 依赖
├── README.md                       # 项目说明文档
└── DEPLOYMENT.md                   # 部署详细文档
```

## ⚙️ 配置说明

### 环境变量详解

| 变量名 | 必填 | 默认值 | 说明 |
|--------|------|--------|------|
| `PROJECT_NAME` | 否 | DocToShortVideo | 项目名称 |
| `PROJECT_VERSION` | 否 | 1.0.0 | 版本号 |
| `API_HOST` | 否 | 0.0.0.0 | API 服务地址 |
| `API_PORT` | 否 | 8000 | API 服务端口 |
| `STREAMLIT_PORT` | 否 | 8501 | 前端服务端口 |
| `LLM_PROVIDER` | 否 | deepseek | 默认 LLM 提供商 |
| `DEEPSEEK_API_KEY` | 是 | - | DeepSeek API 密钥 |
| `DEEPSEEK_API_URL` | 否 | (默认) | DeepSeek API 地址 |
| `MINMAX_API_KEY` | 是 | - | Minmax API 密钥 |
| `MINMAX_API_URL` | 否 | (默认) | Minmax API 地址 |
| `HYPERFRAMES_CLI_PATH` | 否 | hyperframes | HyperFrames CLI 路径 |

### 模型使用策略

| 任务类型 | 使用模型 | 说明 |
|----------|----------|------|
| 内容理解 | DeepSeek | 文档分析、信息提取 |
| 剧情生成 | Minmax | 短剧剧本创作 |
| 分镜脚本 | Minmax | 分镜结构设计 |
| 其他任务 | - | 不需要模型 |

## 📹 视频输出规格

| 参数 | 值 | 说明 |
|------|-----|------|
| **分辨率** | 1080 × 1920 | 竖屏短视频标准 |
| **时长** | 30-60 秒 | 根据内容自动调整 |
| **格式** | MP4 | H.264 编码 |
| **帧率** | 30 FPS | 流畅播放 |
| **宽高比** | 9:16 | 竖屏比例 |
| **字幕** | 内置 | 半透明背景圆角 |
| **动画** | 支持 | fadeIn, slideUp, zoomIn, typewriter |

## 🔧 故障排除

### 常见问题

#### 1. LLM API 连接失败

**症状**: 调用模型时报错 "LLM API error"

**解决方案**:

```bash
# 检查网络连接
ping api.deepseek.com
ping api.minmax.chat

# 验证 API 密钥
curl -H "Authorization: Bearer YOUR_API_KEY" \
  https://api.deepseek.com/v1/models
```

#### 2. 文档上传失败

**症状**: 上传文件时提示 "不支持的文件类型"

**解决方案**:

- 确认文件格式为 PDF、DOCX 或 TXT
- 检查文件大小是否超过限制
- 验证文件名不包含特殊字符

#### 3. 视频渲染失败

**症状**: 渲染节点报错或超时

**解决方案**:

```bash
# 确认 HyperFrames 已安装
hyperframes --version

# 确认 Chromium 已安装
hyperframes check

# 重新安装 HyperFrames
npm install -g hyperframes@latest
```

#### 4. 端口被占用

**症状**: 服务启动时报错 "Port already in use"

**解决方案**:

```bash
# Windows: 查找占用端口的进程
netstat -ano | findstr :8501
taskkill /PID <PID> /F

# Linux/macOS: 查找并终止进程
lsof -i :8501
kill -9 <PID>
```

### 日志调试

```bash
# 查看后端详细日志
cd fastapi
uvicorn main:app --host 0.0.0.0 --port 8000 --reload --log-level debug

# 查看任务数据
cat output/tasks/<task_id>.json

# 查看前端日志
# 浏览器 F12 开发者工具 Console
```

## 🧪 开发指南

### 添加新的 LLM 提供商

1. 在 `common/config.py` 中添加配置项
2. 在 `get_llm_config` 函数中添加提供商映射
3. 在 `common/llm_providers.py` 中更新模型常量
4. 在工作流节点中调用 `LLMProvider(task_type="...")`

### 添加新的文档格式支持

1. 在 `common/utils.py` 的 `validate_file_type` 中添加扩展名
2. 在 `langgraph/nodes/document_loader.py` 中添加加载器逻辑

### 自定义视频模板

修改 `langgraph/nodes/html_generator.py` 中的 `HTML_TEMPLATE` 常量即可自定义 HTML 模板样式。

## 📝 输出示例

### 分镜脚本 JSON 格式

```json
{
  "video_config": {
    "width": 1080,
    "height": 1920,
    "duration": 45,
    "fps": 30
  },
  "title": "短剧标题",
  "description": "视频描述",
  "scenes": [
    {
      "id": "scene_001",
      "duration": 5,
      "background": "linear-gradient(135deg, #667eea 0%, #764ba2 100%)",
      "text": "故事开始...",
      "text_style": {
        "fontSize": "48px",
        "color": "#ffffff",
        "textAlign": "center"
      },
      "animation": "fadeIn",
      "character": null
    }
  ],
  "subtitles": [
    {
      "time": 0,
      "text": "第一集：开篇"
    }
  ]
}
```

## 📜 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 创建 Pull Request

## 📧 联系方式

- 项目主页: https://github.com/your-repo/DocToShortVideo
- 问题反馈: https://github.com/your-repo/DocToShortVideo/issues

---

<p align="center">
  <strong>如果这个项目对你有帮助，请给我们一个 ⭐️</strong>
</p>

<p align="center">
  Made with ❤️ by AI
</p>
