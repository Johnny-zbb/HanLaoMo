# 凡人修仙传 · 韩老魔 AI Agent

一个基于《凡人修仙传》角色韩立的沉浸式 AI 对话系统，支持文本对话、图片生成和语音合成。

## ✨ 特性

- 🎭 **角色扮演**：完全代入韩立（韩老魔）的性格特征和说话风格
- 💬 **流式对话**：实时流式输出，提供流畅的对话体验
- 🖼️ **图片生成**：支持根据描述生成图片（需要 Gemini 图片 API 权限）
- 🎙️ **语音合成**：使用 edge-tts 自动生成韩立的语音回复
- 📝 **Markdown 渲染**：支持富文本和图片的 Markdown 格式展示
- 🎨 **现代化 UI**：基于 React 的美观聊天界面

## 🏗️ 技术栈

### 后端
- **FastAPI**: 高性能 Web 框架
- **OpenAI Python SDK**: LLM 接口调用
- **edge-tts**: 免费高质量语音合成
- **httpx**: HTTP 客户端
- **uv**: Python 包管理器

### 前端
- **React 18**: UI 框架
- **Vite**: 构建工具
- **react-markdown**: Markdown 渲染
- **@microsoft/fetch-event-source**: SSE 流式传输

## 📦 项目结构

```
HanLaoMo/
├── backend/                 # 后端服务
│   ├── agent.py            # 韩立 AI Agent 核心逻辑
│   ├── main.py             # FastAPI 服务入口
│   ├── tts_service.py      # 语音合成服务
│   ├── .env                # 环境变量配置
│   ├── requirements.txt    # Python 依赖
│   ├── audio_cache/        # 生成的音频缓存
│   ├── generated_images/   # 生成的图片缓存
│   └── uploads/            # 用户上传文件
│
└── frontend/               # 前端应用
    ├── src/
    │   ├── components/     # React 组件
    │   │   ├── ChatInterface.jsx
    │   │   ├── MarkdownRenderer.jsx
    │   │   └── TypewriterText.jsx
    │   ├── services/       # API 服务
    │   │   └── api.js
    │   └── App.jsx         # 应用入口
    ├── package.json
    └── vite.config.js
```

## 🚀 快速开始

### 前置要求

- Python 3.10+
- Node.js 18+
- pnpm (推荐) 或 npm

### 1. 克隆项目

```bash
git clone <repository-url>
cd HanLaoMo
```

### 2. 后端设置

```bash
cd backend

# 创建虚拟环境
uv venv

# 激活虚拟环境
# Windows:
.venv\Scripts\activate
# Linux/Mac:
source .venv/bin/activate

# 安装依赖
uv pip install -r requirements.txt

# 配置环境变量
# 编辑 .env 文件，设置以下变量：
# LLM_API_KEY=your_api_key_here
# LLM_BASE_URL=http://localhost:8045/v1

# 启动后端服务
python main.py
```

后端将在 `http://127.0.0.1:8000` 运行

### 3. 前端设置

```bash
cd frontend

# 安装依赖
pnpm install

# 启动开发服务器
pnpm run dev
```

前端将在 `http://localhost:5173` 运行

## 🔧 配置说明

### 后端配置 (.env)

```env
LLM_API_KEY=your_api_key_here
LLM_BASE_URL=http://localhost:8045/v1
```

### API 模型配置

- **对话模型**: `gpt-4o` (可在 `agent.py` 中修改)
- **图片模型**: `gemini-3-pro-image-2k-3x4` (需要订阅)
- **语音模型**: `zh-CN-YunxiNeural` (edge-tts)

## 📖 使用说明

### 基本对话

直接在聊天框输入文字，韩立会以其特有的谨慎、古风的方式回复。

### 图片生成

在对话中表达"想看"某样东西，例如：
- "我想看一下紫灵"
- "给我展示一下天南的风景"

韩立会调用图片生成 API 并在对话中展示图片。

### 语音播放

每次对话结束后，系统会自动生成韩立的语音并播放。

## 🎭 角色特征

韩立（韩老魔）的性格设定：

- 心思缜密，生性谨慎
- 说话做事滴水不漏，喜欢留后手
- 对陌生人保持警惕，常称呼平辈为"道友"
- 虽追求长生大道，但并非无情无义
- 语言带有古风韵味，自称"在下"或"韩某"

## 🛠️ 开发指南

### 添加新功能

1. **修改 Agent 行为**: 编辑 `backend/agent.py` 中的 `system_prompt`
2. **添加工具函数**: 在 `agent.py` 的 `tools` 数组中定义新工具
3. **前端组件**: 在 `frontend/src/components/` 添加新组件

### 调试技巧

- 后端日志会显示在运行 `python main.py` 的终端
- 前端日志在浏览器开发者工具的 Console 中
- 检查 `audio_cache/` 和 `generated_images/` 目录确认文件生成

## ⚠️ 已知问题

1. **图片生成权限**: 需要 Gemini 图片 API 订阅，否则会返回 `PERMISSION_DENIED` 错误
2. **429 错误**: API 请求过于频繁时会触发限流，系统会自动重试

## 📝 更新日志

### v1.0.0 (2026-01-17)

- ✅ 实现基础对话功能
- ✅ 支持流式输出
- ✅ 集成 TTS 语音合成
- ✅ 添加 Markdown 渲染
- ✅ 实现图片生成（需要权限）
- ✅ 优化前端 UI 体验

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License

## 🙏 致谢

- 《凡人修仙传》原著作者：忘语
- OpenAI API
- edge-tts 项目
- React 社区
