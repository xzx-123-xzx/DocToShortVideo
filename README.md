# DocToShortVideo 🎬

AI 驱动的文档转短视频生成系统 - 将 PDF/DOCX/TXT 文档自动转换为精美的竖屏短视频

简体中文

---

## 项目简介

**DocToShortVideo** 是一套全链路自动化 AI 短剧生成智能体系统，基于 LangGraph 搭建多节点智能体工作流，结合 FastAPI 后端服务 + Streamlit 精美可视化前端，实现 **PDF/DOCX/TXT 文档上传 → 文本智能拆分 → 内容提炼 → 短剧剧本创作 → 标准化分镜脚本生成 → 自动产出 HyperFrames 动画 HTML → 一键渲染竖屏 MP4 短视频** 全流程无人值守自动化。

用户仅需上传科普、故事、文案类文档，系统依托大模型完成从原始文稿到成片短剧的全链路 AI 创作，依托 HyperFrames 网页动画渲染引擎自动生成 1080×1920 竖屏短视频，自带画面动画、台词字幕，无需剪辑软件、无需人工拆分脚本与制作画面，落地文档快速变现、知识科普短视频批量生产、自媒体内容自动化量产场景。

## ✨ 核心功能

### 📄 文档处理
- **多格式支持** - 支持 PDF、DOCX、TXT 等主流文档格式
- **智能加载** - 自动检测文件类型并解析内容
- **清洗切分** - 去除噪声字符，按语义智能切分文档

### 🧠 AI 智能创作
- **内容理解** - 深度理解文档内容，提取关键信息和结构
- **剧情生成** - AI 根据内容生成紧凑、有吸引力的短剧剧本
- **分镜设计** - 自动生成包含场景、字幕、动画的专业分镜脚本

### 🎬 视频生成
- **HTML 动画** - 自动生成 HyperFrames 动画模板
- **视频渲染** - 一键渲染 1080×1920 竖屏 MP4
- **精美特效** - 支持淡入、滑动、缩放等动画效果
- **GPU 加速** - 支持 --workers 4 --gpu 参数，渲染速度提升 3-5 倍

### 🎨 用户界面
- **现代化 UI** - Streamlit 精美可视化界面
- **实时进度** - 全流程进度实时展示，状态一目了然
- **视频预览** - 生成完成后在线预览与下载
- **深色主题** - 美观的深色渐变背景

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
│    │ /upload    │   │ /task      │   │ /ws (WebSocket)          │ │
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
│                           模型服务层                                  │
│    ┌────────────────────────────┐  ┌────────────────────────────┐  │
│    │   DeepSeek (文字生成)       │  │   Minmax (文字生成)         │  │
│    │   - 内容理解                │  │   - 剧情生成                │  │
│    │   - 剧情生成                │  │   - 分镜脚本                │  │
│    │   - 分镜脚本                │  │                            │  │
│    └────────────────────────────┘  └────────────────────────────┘  │
└──────────────────────────────────────────────────────────────────────┘
```

## 📋 工作流程详解

### 8 个智能节点

| 节点 | 名称 | 职责 | 模型 | 进度 |
|------|------|------|------|------|
| 1 | [文档加载](file:///d:/pycharm/daima/DocToShortVideo/ai_langgraph/nodes/document_loader.py) | 读取 PDF/DOCX/TXT 文件，提取原始文本 | - | 12% |
| 2 | [文档清洗切分](file:///d:/pycharm/daima/DocToShortVideo/ai_langgraph/nodes/document_cleaner.py) | 去除噪声字符，按语义智能切分 | - | 13% |
| 3 | [内容理解](file:///d:/pycharm/daima/DocToShortVideo/ai_langgraph/nodes/content_understanding.py) | AI 深度分析，提取标题、要点、人物、事件 | DeepSeek / Minmax | 12% |
| 4 | [剧情生成](file:///d:/pycharm/daima/DocToShortVideo/ai_langgraph/nodes/plot_generator.py) | 将内容改编成紧凑的短视频剧本，直接输出分镜 JSON | DeepSeek / Minmax | 13% |
| 5 | [分镜脚本](file:///d:/pycharm/daima/DocToShortVideo/ai_langgraph/nodes/storyboard_structurer.py) | 生成详细的分镜脚本，包含场景、字幕、动画 | DeepSeek / Minmax | 12% |
| 6 | [HTML 生成](file:///d:/pycharm/daima/DocToShortVideo/ai_langgraph/nodes/html_generator.py) | 生成 HyperFrames 动画 HTML，输出到 outputs/htmls/ | - | 13% |
| 7 | [视频渲染](file:///d:/pycharm/daima/DocToShortVideo/ai_langgraph/nodes/video_renderer.py) | 将 HTML 动画渲染为 MP4 视频，使用 Edge 浏览器 | - | 12% |
| 8 | [最终输出](file:///d:/pycharm/daima/DocToShortVideo/ai_langgraph/nodes/output_node.py) | 打包结果，保存视频，更新任务状态 | - | 13% |

## 🛠️ 技术栈

| 类别 | 技术 | 版本 | 说明 |
|------|------|------|------|
| **前端框架** | Streamlit | 1.40+ | 现代化 Python Web 界面 |
| **后端框架** | FastAPI | 0.115+ | 高性能 REST API |
| **工作流编排** | LangGraph | 0.2+ | 智能体工作流 |
| **文档解析** | PyPDF | 5.0+ | PDF 文件处理 |
| **文档解析** | python-docx | 1.1+ | Word 文件处理 |
| **文本拆分** | langchain-text-splitters | 0.3+ | 智能文本切分 |
| **HTTP 客户端** | requests | 2.32+ | API 调用 |
| **环境配置** | python-dotenv | 1.0+ | 配置管理 |
| **模板引擎** | Jinja2 | 3.1+ | HTML 模板渲染 |
| **文字模型** | DeepSeek / Minmax | - | 双模型支持，可切换 |
| **视频渲染** | HyperFrames CLI | - | 使用本机 Edge 浏览器渲染 |

## 💻 环境要求

### 硬件要求

| 资源 | 最低配置 | 推荐配置 | 说明 |
|------|----------|----------|------|
| **CPU** | 2 核 | 4 核+ | 处理文档解析和 API 调用 |
| **内存** | 4 GB | 8 GB+ | 保障流畅运行 |
| **GPU** | ❌ 不需要 | NVIDIA GPU (可选) | GPU 加速视频渲染 |
| **存储** | 10 GB | 20 GB+ | 用于临时文件和视频输出 |
| **网络** | 稳定网络 | 高速网络 | 必须能访问 DeepSeek/Minmax API |

### 软件要求

- **操作系统**: Windows 10+ / macOS 10.14+ / Linux (Ubuntu 20.04+)
- **Python**: 3.10 或更高版本
- **Node.js**: 18+ (用于 HyperFrames CLI)
- **Edge 浏览器**: Windows 自带 Edge 或手动安装

## 🚀 快速开始

### 1. 项目目录

项目目录已创建在：`d:\pycharm\daima\DocToShortVideo`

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
# 全局安装 HyperFrames CLI
npm install -g hyperframes
```

### 5. 配置环境变量

复制模板文件并填写配置：

```bash
# 复制环境变量模板
cp .env.example .env
```

编辑 [`.env`](file:///d:/pycharm/daima/DocToShortVideo/.env.example) 文件：

```env
# LLM Configuration
# 选择您的 LLM 提供商: deepseek 或 minmax
LLM_PROVIDER=deepseek

# DeepSeek API (https://platform.deepseek.com/)
DEEPSEEK_API_KEY=your_deepseek_api_key_here

# Minmax API (https://api.minmax.chat/)
MINMAX_API_KEY=your_minmax_api_key_here

# FastAPI Server Configuration
FASTAPI_HOST=0.0.0.0
FASTAPI_PORT=8000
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

#### 方式一：使用启动脚本（推荐）

```bash
python run.py
# 选择 3 同时启动前后端
```

#### 方式二：分别启动

**终端 1 - 启动 FastAPI 后端**：

```bash
uvicorn ai_fastapi.main:app --host 0.0.0.0 --port 8000 --reload
```

**终端 2 - 启动 Streamlit 前端**：

```bash
streamlit run ai_streamlit/app.py
```

### 8. 访问应用

启动成功后，打开浏览器访问：

- **前端界面**: http://localhost:8501
- **API 文档**: http://localhost:8000/docs

## 📖 使用指南

### 基本使用流程

1. **打开应用** - 访问 http://localhost:8501
2. **上传文档** - 点击上传区域，选择 PDF/DOCX/TXT 文件
3. **开始生成** - 点击"🚀 开始生成"按钮
4. **等待处理** - 查看实时进度条和状态更新
5. **预览视频** - 视频生成完成后点击播放预览
6. **下载结果** - 点击"📥 下载视频"按钮保存到本地

### 界面功能

#### 上传区域
- 支持拖拽或点击选择文件
- 显示已选择文件信息
- 文件类型自动验证

#### 进度追踪
- 实时进度条 (0-100%)
- 当前处理节点显示
- 状态标签（处理中/成功/失败）
- 实时消息提示

#### 视频预览
- 内置视频播放器
- 播放/暂停/进度控制
- 一键下载按钮

### API 调用示例

#### 1. 上传文档

```bash
curl -X POST "http://localhost:8000/api/v1/upload" \
  -H "accept: application/json" \
  -F "file=@document.pdf"
```

响应：

```json
{
  "task_id": "uuid-string",
  "status": "pending",
  "message": "文档上传成功，任务已开始处理"
}
```

#### 2. 查询任务状态

```bash
curl -X GET "http://localhost:8000/api/v1/task/uuid-string"
```

响应：

```json
{
  "task_id": "uuid-string",
  "status": "processing",
  "progress": 50,
  "current_node": "content_understanding",
  "message": "正在理解文档内容...",
  "error": null,
  "video_path": null
}
```

#### WebSocket 实时状态

```javascript
// 连接 WebSocket
const ws = new WebSocket('ws://localhost:8000/api/v1/ws/uuid-string');

ws.onmessage = function(event) {
    const data = JSON.parse(event.data);
    console.log('进度:', data.progress + '%');
    console.log('状态:', data.message);
};
```

## 📁 项目结构

```
DocToShortVideo/
├── common/                          # 公共模块
│   ├── __init__.py
│   ├── path_utils.py                # 路径工具类 (get_project_root, get_videos_dir)
│   ├── config.py                    # 配置管理 (Config, get_config, load_config)
│   ├── llm.py                       # LLM 提供商封装 (get_llm)
│   ├── logger.py                    # 日志工具 (get_logger)
│   ├── models.py                    # 数据模型 (Storyboard, StoryboardScene, TaskState)
│   ├── constants.py                 # 常量 (TaskStatus, NodeNames)
│   └── exceptions.py                # 自定义异常
│
├── ai_langgraph/                    # LangGraph 工作流
│   ├── __init__.py
│   ├── prompts.py                   # 提示词模板
│   ├── workflow.py                  # 工作流组装 (build_workflow, workflow_app)
│   ├── render_utils.py              # HyperFrames 渲染工具
│   └── nodes/                       # 8 个工作流节点
│       ├── __init__.py
│       ├── document_loader.py       # 节点1: 文档加载
│       ├── document_cleaner.py      # 节点2: 文档清洗切分
│       ├── content_understanding.py # 节点3: 内容理解
│       ├── plot_generator.py        # 节点4: 剧情生成
│       ├── storyboard_structurer.py # 节点5: 分镜脚本
│       ├── html_generator.py        # 节点6: HTML 生成
│       ├── video_renderer.py        # 节点7: 视频渲染
│       └── output_node.py           # 节点8: 最终输出
│
├── ai_fastapi/                      # FastAPI 后端
│   ├── __init__.py
│   ├── main.py                      # 应用入口 (app, CORS, routers)
│   ├── models/                      # API 数据模型
│   │   ├── __init__.py
│   │   ├── request.py               # 请求模型
│   │   └── response.py              # 响应模型
│   ├── services/                    # 业务服务层
│   │   ├── __init__.py
│   │   └── task_service.py          # 任务管理服务
│   └── api/                         # API 路由
│       ├── __init__.py
│       ├── routes.py                # HTTP 路由
│       └── websocket.py             # WebSocket 路由
│
├── ai_streamlit/                    # Streamlit 前端
│   ├── __init__.py
│   ├── app.py                       # 主应用 (UI, 状态管理)
│   ├── styles.py                    # 自定义样式
│   ├── pages/                       # 多页面 (预留)
│   │   └── __init__.py
│   └── components/                  # UI 组件 (预留)
│       └── __init__.py
│
├── templates/                       # 模板目录
│   └── hyperframes/
│       └── base_template.html       # HyperFrames 基础模板
│
├── outputs/                         # 输出目录
│   ├── videos/                     # 生成的视频 (MP4)
│   ├── scripts/                    # 分镜脚本 (JSON)
│   ├── htmls/                      # 生成的 HTML 动画文件
│   ├── tests/                      # 测试输出目录
│   └── tasks/                      # 任务数据 (自动创建)
│
├── uploads/                        # 上传文件目录
├── logs/                           # 日志目录
│
├── .env.example                    # 环境变量模板
├── requirements.txt               # Python 依赖
├── run.py                          # 启动脚本
└── README.md                       # 项目说明文档
```

## ⚙️ 配置说明

### 环境变量详解

| 变量名 | 必填 | 默认值 | 说明 |
|--------|------|--------|------|
| `LLM_PROVIDER` | 否 | deepseek | 默认 LLM 提供商 (deepseek/minmax) |
| `DEEPSEEK_API_KEY` | 是 | - | DeepSeek API 密钥 |
| `MINMAX_API_KEY` | 是 | - | Minmax API 密钥 |
| `FASTAPI_HOST` | 否 | 0.0.0.0 | API 服务地址 |
| `FASTAPI_PORT` | 否 | 8000 | API 服务端口 |

### 切换 LLM 提供商

在 [`.env`](file:///d:/pycharm/daima/DocToShortVideo/.env.example) 文件中修改：

```env
# 使用 DeepSeek
LLM_PROVIDER=deepseek

# 或使用 Minmax
LLM_PROVIDER=minmax
```

## 📹 视频输出规格

| 参数 | 值 | 说明 |
|------|-----|------|
| **分辨率** | 1080 × 1920 | 竖屏短视频标准 |
| **时长** | 30-60 秒 | 根据内容自动调整 |
| **格式** | MP4 | H.264 编码 |
| **帧率** | 30 FPS | 流畅播放 |
| **宽高比** | 9:16 | 竖屏比例 |
| **字幕** | 内置 | 半透明背景圆角 |
| **浏览器** | Edge | 使用本机 Edge 渲染 |
| **渲染加速** | --workers 4 --gpu | 3-5 倍速度提升 |

## 🔧 HyperFrames 渲染配置

### 渲染命令格式

系统使用以下命令渲染视频：

```bash
hyperframes.cmd capture "file:///D:/path/to/html.html" -o "D:/path/to/output.mp4" --browser-executable "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe" --no-sandbox --workers 4 --gpu
```

### 关键参数说明

| 参数 | 说明 |
|------|------|
| `capture` | HyperFrames 子命令，用于捕获页面 |
| `file:///` | 本地文件协议，HTML 路径必须使用此协议 |
| `--browser-executable` | 指定本机 Edge 浏览器路径 |
| `--no-sandbox` | 禁用沙箱模式，避免权限问题 |
| `--workers 4` | 使用 4 个 worker 加速渲染 |
| `--gpu` | 启用 GPU 硬件加速 |

### HTML 页面配置

HTML 文件需要在 `<body>` 标签中配置 data 属性：

```html
<body data-composition-id="video" data-width="1080" data-height="1920" data-duration="30" data-fps="30">
```

## 📝 分镜脚本 JSON 格式

```json
{
  "title": "短剧标题",
  "total_duration": 45,
  "resolution": "1080x1920",
  "aspect_ratio": "9:16",
  "scenes": [
    {
      "shot_id": 1,
      "description": "场景描述内容",
      "start": 0,
      "duration": 15,
      "subtitle": "字幕内容",
      "camera_move": "固定/推/拉/摇/移"
    }
  ]
}
```

## 🔧 故障排除

### 常见问题

#### 1. LLM API 连接失败

**症状**: 调用模型时报错

**解决方案**:
- 检查网络连接是否正常
- 验证 API Key 是否正确
- 检查 `.env` 文件是否存在于项目根目录
- 查看 `logs/app.log` 获取详细错误信息

#### 2. 端口被占用

**症状**: 服务启动时报错 "Port already in use"

**解决方案**:

```bash
# Windows: 查找占用端口的进程
netstat -ano | findstr :8000
netstat -ano | findstr :8501
taskkill /PID <PID> /F
```

#### 3. 依赖安装失败

**症状**: `pip install` 时报错

**解决方案**:
- 确保使用 Python 3.10+
- 尝试使用国内镜像源：
```bash
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

#### 4. 文件上传失败

**症状**: 前端提示上传错误

**解决方案**:
- 确保后端服务正在运行
- 检查文件大小（建议 100MB 以内）
- 验证文件格式为 PDF、DOCX 或 TXT
- 查看浏览器控制台 (F12) 获取错误详情

#### 5. HyperFrames 渲染失败

**症状**: 视频渲染节点报错 "HyperFrames CLI 未安装"

**解决方案**:
```bash
# 确认 HyperFrames 已安装
npm list -g hyperframes

# 如果未安装，全局安装
npm install -g hyperframes

# 确认 Edge 浏览器存在
dir "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
```

#### 6. 渲染超时

**症状**: HyperFrames 渲染超时

**解决方案**:
- 检查 HTML 文件是否过大
- 确认 Edge 浏览器可以正常打开
- 检查系统资源是否充足

## 🧪 开发指南

### 添加新的工作流节点

1. 在 `ai_langgraph/nodes/` 下创建新文件 `my_node.py`
2. 实现节点函数：`def my_node(state: Dict[str, Any]) -> Dict[str, Any]`
3. 在 `ai_langgraph/nodes/__init__.py` 中导出
4. 在 `ai_langgraph/workflow.py` 中注册到工作流

### 自定义视频模板

修改 [`templates/hyperframes/base_template.html`](file:///d:/pycharm/daima/DocToShortVideo/templates/hyperframes/base_template.html) 即可自定义 HTML 模板样式。

## 📜 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 创建 Pull Request

---

<p align="center">
  <strong>如果这个项目对你有帮助，请给我们一个 ⭐️</strong>
</p>

<p align="center">
  Made with ❤️ by AI
</p>
