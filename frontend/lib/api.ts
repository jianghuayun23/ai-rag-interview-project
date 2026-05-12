export const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api";

export async function login(email: string, password: string) {
  const response = await fetch(`${API_BASE}/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
  if (!response.ok) throw new Error("登录失败");
  return response.json();
}

export async function uploadResume(file: File) {
  const form = new FormData();
  form.append("file", file);
  const response = await fetch(`${API_BASE}/documents/upload`, { method: "POST", body: form });
  const data = await response.json();
  if (!response.ok) throw new Error(data.detail ?? "上传失败");
  return data;
}

export async function streamQuestion(
  question: string,
  topK: number,
  handlers: {
    onContexts: (contexts: HitContext[]) => void;
    onToken: (token: string) => void;
    onDone: (usage: TokenUsage) => void;
  },
) {
  const response = await fetch(`${API_BASE}/chat/stream`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question, top_k: topK }),
  });
  if (!response.ok || !response.body) throw new Error("问答请求失败");

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";
  while (true) {
    const { value, done } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });
    const events = buffer.split("\n\n");
    buffer = events.pop() ?? "";
    for (const event of events) parseSse(event, handlers);
  }
}

function parseSse(
  raw: string,
  handlers: {
    onContexts: (contexts: HitContext[]) => void;
    onToken: (token: string) => void;
    onDone: (usage: TokenUsage) => void;
  },
) {
  const event = raw.match(/^event: (.+)$/m)?.[1];
  const dataLine = raw.match(/^data: (.+)$/m)?.[1];
  if (!event || !dataLine) return;
  const data = JSON.parse(dataLine);
  if (event === "contexts") handlers.onContexts(data.contexts);
  if (event === "token") handlers.onToken(data.token);
  if (event === "done") handlers.onDone(data.usage ?? {});
}

export type HitContext = {
  rank: number;
  score: number;
  section: string;
  snippet: string;
};

export type TokenUsage = {
  prompt_tokens?: number;
  completion_tokens?: number;
  total_tokens?: number;
};
