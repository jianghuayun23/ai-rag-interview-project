# AI RAG Interview Project

AI 简历知识库助手，适合 Java 后端 / AI 方向面试展示。项目用 Next.js + Tailwind 做响应式前端，用 FastAPI 暴露 API，用 Chroma 做向量库，用 OpenAI API 完成 `text-embedding-3-small` 向量化和流式回答。

## 项目介绍

用户上传 PDF 简历后，后端会解析文本、按简历 section 做 chunk、调用 embedding pipeline 写入 Chroma。提问时系统执行 retrieval top-k，把命中的上下文片段注入 prompt，要求模型只基于上下文回答并给出引用，前端以 SSE 流式展示回答和命中的上下文片段。

默认开启 `MOCK_LLM=true`，没有 OpenAI Key 也能本地跑通。部署或真实演示时设置 `MOCK_LLM=false` 并配置 `OPENAI_API_KEY`。

## 架构图

```mermaid
flowchart LR
  U["User"] --> FE["Next.js + Tailwind"]
  FE --> API["FastAPI API Layer"]
  API --> APP["Application Services"]
  APP --> PDF["PDF Loader"]
  APP --> CHUNK["Section-aware Chunker"]
  APP --> OAI["OpenAI Gateway"]
  APP --> CHROMA["Chroma Vector DB"]
  OAI --> EMB["text-embedding-3-small"]
  OAI --> CHAT["Streaming Chat Model"]
  CHROMA --> RET["Top-K Retrieval"]
  RET --> PROMPT["Prompt + Context Injection"]
  PROMPT --> CHAT
  CHAT --> FE
```

## RAG 流程图

```mermaid
sequenceDiagram
  participant User
  participant UI as Next.js UI
  participant API as FastAPI
  participant RAG as RAG Service
  participant DB as Chroma
  participant LLM as OpenAI
  User->>UI: 上传 PDF 简历
  UI->>API: POST /api/documents/upload
  API->>RAG: parse + chunk
  RAG->>LLM: embeddings(text-embedding-3-small)
  RAG->>DB: upsert chunks
  User->>UI: 提问
  UI->>API: POST /api/chat/stream
  API->>DB: query top-k
  API->>LLM: prompt with retrieved context
  LLM-->>UI: SSE token stream
  API-->>UI: contexts + token usage
```

## 项目结构

```text
ai-rag-interview-project/
  backend/
    app/
      domain/            # dataclass entities
      application/       # chunking, ingestion, RAG orchestration
      infrastructure/    # OpenAI, Chroma, PDF loader
      interfaces/api/    # FastAPI routes and schemas
      core/              # config and dependency wiring
    scripts/             # sample PDF generator
    tests/
  frontend/
    app/                 # Next.js App Router
    lib/                 # API and SSE client
  docs/API.md
  docker-compose.yml
  render.yaml
  .env.example
```

## 本地启动

```bash
cd ai-rag-interview-project
cp .env.example .env

cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scripts/generate_sample_pdf.py
uvicorn app.main:app --reload --port 8000
```

另开终端：

```bash
cd ai-rag-interview-project/frontend
npm install
npm run dev
```

访问：

- Frontend: `http://localhost:3000`
- API docs: `http://localhost:8000/docs`
- Sample PDF: `backend/samples/sample_resume.pdf`

## Docker 启动

```bash
cd ai-rag-interview-project
cp .env.example .env
docker compose up --build
```

## 部署教程

### Render Backend

1. 在 Render 新建 Web Service，Root Directory 选择 `backend`。
2. Build Command: `pip install -r requirements.txt`
3. Start Command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
4. 配置环境变量：`OPENAI_API_KEY`、`MOCK_LLM=false`、`CHROMA_PATH`、`UPLOAD_DIR`。
5. 部署后记录后端 URL，例如 `https://ai-rag-interview-backend.onrender.com/api`。

### Vercel Frontend

1. 在 Vercel 导入仓库，Root Directory 选择 `frontend`。
2. 设置环境变量 `NEXT_PUBLIC_API_BASE_URL=https://your-render-url/api`。
3. Deploy。

## API Docs

详细接口见 [docs/API.md](docs/API.md)，FastAPI 交互文档见 `/docs`。

## 面试回答模板

**项目怎么介绍？**  
这是一个面向简历问答场景的 RAG 系统。它把 PDF 简历解析成文本，采用 section-aware chunk strategy 切分，使用 `text-embedding-3-small` 生成向量并写入 Chroma。用户提问时，系统按 top-k 检索相关 chunk，将上下文注入 prompt，并通过 SSE 流式返回答案和引用片段。

**如何降低幻觉？**  
我在 system prompt 中明确要求只基于检索上下文回答；当上下文不足时直接说明证据不足；每个事实都要求带 `[1]` 这类引用；前端同步展示命中的 chunk，让面试官能看到答案来源。

**chunk 策略是什么？**  
先按简历常见 section，例如 Summary、Projects、Skills、Experience 切块，再在 section 内做固定窗口切分，默认 `900` 字符、`160` overlap。这样兼顾语义完整性和召回率。

**为什么用 streaming？**  
RAG 回答可能较长，SSE 可以让用户先看到 token 流，降低等待感，也方便展示真实产品体验。后端同时记录 prompt/completion/total tokens，便于成本观测。

**Clean Architecture 体现在哪里？**  
`domain` 放实体，`application` 放业务流程，`infrastructure` 放 OpenAI、Chroma、PDF 解析等外部依赖，`interfaces/api` 放 FastAPI 路由。业务逻辑不直接依赖 Web 框架细节。

## Commit Message 规范

使用 Conventional Commits：

- `feat: add resume rag assistant`
- `fix: handle pdf upload validation`
- `docs: update deployment guide`
- `test: cover chunk strategy`

