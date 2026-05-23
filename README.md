# InfoIngestSys - Daily Mail Ingest & Tracking System

日常信息流自动化提取与处理系统 (`InfoIngestSys`)。该系统具备高效的数据拉取、智能结构化提炼和现代化前端交互能力。

---

## 1. 核心能力 (Core Capabilities)

### 📥 自动邮件抓取 (Auto-Ingestion)
* **双渠道支持**：集成 Google Gmail API 与 Microsoft Graph API (O365 库)，支持对主流个人及企业邮箱的订阅邮件进行自动化抓取。
* **安全 OAuth 2.0 认证**：采用标准 OAuth 2.0 鉴权流，持久化保存 Token，不在本地存储任何账号或明文密码。
* **精准发件人过滤**：支持自定义订阅发件人白名单，目前 Gmail 白名单已包含 11 个核心科技/财经资讯来源（如 `Latent.Space`、`AINews`、`Medium Daily Digest`、`Snack Prompt`、`Investing.com` 等）。
* **一键远程清理**：支持按 YYYY/MM/DD 精确到日，一键安全清理邮箱中匹配白名单的安全订阅邮件，降低垃圾积压，具备安全删除保护。

### 🧠 结构驱动提炼 (Structure-Driven Extraction)
* **遵循邮件原生框架**：放弃单一呆板的固定分类模板。提取引擎会自动识别邮件正文中特有的粗体或大标题（如 `AI Twitter Recap`、`Today's Highlights`、`Coding-Agent` 等），并根据这些原生标题划分板块，确保逻辑自恰。
* **量化与价值导向 (Value Highlights)**：提取算法会优先提炼金额、估值、性能提升（如速度加快、收敛性更好）等高应用价值指标，并使用金黄色高亮 (`.highlight-value`) 在表格中醒目展示。
* **效率优先提取**：自动定位并直接提取编辑者在邮件末尾提供的 Key Takeaways 或重点列表，最大程度压缩阅读冗余。

### 🎨 现代化交互看板 (Interactive Dashboard)
* **暗黑玻璃拟物风格 (WOW Glassmorphism UI)**：基于 `Outfit` 与 `Noto Sans SC` 现代字体的暗黑毛玻璃界面，具备流畅的悬浮高亮反馈。
* **信源精美徽章**：针对 Gmail (红色微光) 和 Outlook (蓝色微光) 来源进行细致的徽章样式归类。
* **已读状态持久化**：点击列表任意行会即时标记为半透明“已读”状态，利用浏览器的 `localStorage` 实现刷新后状态不丢失。
* **用户兴趣追踪**：点击新闻条目时，前端会自动向后端 `/api/track` 接口发送 POST 追踪请求，数据经 `pydantic` 校验后序列化写入到 `vita-news-ingest.json`，构建起个人的长期兴趣知识库。

---

## 2. 系统物理拓扑 (System Topology)

```mermaid
graph TD
    subgraph Windows Host (D:\app\InfoIngestSys)
        A[main.py: FastAPI Backend] -->|OAuth 2.0| B[Gmail / Outlook APIs]
        A -->|Fetch Raw| C[data/raw_emails.json]
        D[agent_workflow.py] -->|Trigger Ingest| A
        E[generate_html.py] -->|Heuristic Summary & Override| F[data/index.html]
        C --> E
        F -->|Fetch /api/track| A
        A -->|Save Click Log| G[data/vita-news-ingest.json]
    end
    subgraph Docker Container (infoingest_api)
        A
    end
```

* **后端服务**：构建于 Docker 容器中，暴露 `8000` 端口供本地或宿主机静态视图联调。
* **本地资产映射**：`data/` 目录中的 `index.html` 可在宿主机直接双击预览；`vita-news-ingest.json` 用于版本追踪和进一步的模型学习喂料。
