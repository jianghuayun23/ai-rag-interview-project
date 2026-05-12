# API Docs

Swagger UI is available at `http://localhost:8000/docs`.

## POST `/api/auth/login`

Mock login for interview demos.

```json
{ "email": "interviewer@example.com", "password": "password" }
```

## POST `/api/documents/upload`

Multipart upload. Field name: `file`. Only PDF files are accepted. Default max size: `8MB`.

Returns document id, chunk count, and chunk strategy.

## POST `/api/chat/stream`

Streams Server-Sent Events.

```json
{ "question": "候选人的 RAG 项目亮点是什么？", "top_k": 5 }
```

Events:

- `contexts`: retrieved chunks and similarity scores
- `token`: generated answer token
- `done`: final answer metadata and token usage

## GET `/api/health`

Returns backend status and Chroma collection count.
