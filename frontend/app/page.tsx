"use client";

import { FormEvent, useState } from "react";
import { FileUp, Loader2, LogIn, MessageSquareText, ShieldCheck } from "lucide-react";
import { login, streamQuestion, uploadResume } from "@/lib/api";
import type { HitContext, TokenUsage } from "@/lib/api";

export default function Home() {
  const [token, setToken] = useState("");
  const [email, setEmail] = useState("interviewer@example.com");
  const [file, setFile] = useState<File | null>(null);
  const [uploadInfo, setUploadInfo] = useState("");
  const [question, setQuestion] = useState("候选人的 Java 后端和 AI RAG 项目经验有哪些亮点？");
  const [answer, setAnswer] = useState("");
  const [contexts, setContexts] = useState<HitContext[]>([]);
  const [usage, setUsage] = useState<TokenUsage>({});
  const [loading, setLoading] = useState("");
  const [error, setError] = useState("");
  const [topK, setTopK] = useState(5);

  async function onLogin(event: FormEvent) {
    event.preventDefault();
    setError("");
    setLoading("login");
    try {
      const data = await login(email, "password");
      setToken(data.token);
    } catch (err) {
      setError(err instanceof Error ? err.message : "登录失败");
    } finally {
      setLoading("");
    }
  }

  async function onUpload() {
    if (!file) return;
    setError("");
    setLoading("upload");
    try {
      const data = await uploadResume(file);
      setUploadInfo(`${data.filename} · ${data.chunk_count} chunks · ${data.chunk_strategy}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "上传失败");
    } finally {
      setLoading("");
    }
  }

  async function onAsk(event: FormEvent) {
    event.preventDefault();
    setError("");
    setAnswer("");
    setContexts([]);
    setUsage({});
    setLoading("chat");
    try {
      await streamQuestion(question, topK, {
        onContexts: setContexts,
        onToken: (piece) => setAnswer((current) => current + piece),
        onDone: setUsage,
      });
    } catch (err) {
      setError(err instanceof Error ? err.message : "问答失败");
    } finally {
      setLoading("");
    }
  }

  return (
    <main className="min-h-screen bg-[linear-gradient(180deg,#f7faf9_0%,#eaf1ef_100%)]">
      <section className="mx-auto grid max-w-7xl gap-6 px-4 py-6 md:grid-cols-[360px_1fr] lg:py-8">
        <aside className="space-y-4">
          <div className="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
            <div className="mb-4 flex items-center gap-3">
              <ShieldCheck className="h-6 w-6 text-pine" />
              <div>
                <h1 className="text-xl font-semibold">AI 简历知识库助手</h1>
                <p className="text-sm text-slate-500">Next.js · FastAPI · Chroma · OpenAI</p>
              </div>
            </div>
            <form onSubmit={onLogin} className="space-y-3">
              <input className="w-full rounded-md border px-3 py-2 text-sm" value={email} onChange={(event) => setEmail(event.target.value)} />
              <button className="flex w-full items-center justify-center gap-2 rounded-md bg-ink px-3 py-2 text-sm font-medium text-white" type="submit">
                {loading === "login" ? <Loader2 className="h-4 w-4 animate-spin" /> : <LogIn className="h-4 w-4" />}
                Mock 登录
              </button>
            </form>
            {token && <p className="mt-3 text-sm text-pine">已登录，可上传简历并提问。</p>}
          </div>

          <div className="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
            <label className="mb-2 block text-sm font-medium">上传 PDF 简历</label>
            <input
              type="file"
              accept="application/pdf"
              className="w-full rounded-md border px-3 py-2 text-sm"
              onChange={(event) => setFile(event.target.files?.[0] ?? null)}
            />
            <button
              disabled={!file || loading === "upload"}
              onClick={onUpload}
              className="mt-3 flex w-full items-center justify-center gap-2 rounded-md bg-pine px-3 py-2 text-sm font-medium text-white disabled:cursor-not-allowed disabled:opacity-50"
            >
              {loading === "upload" ? <Loader2 className="h-4 w-4 animate-spin" /> : <FileUp className="h-4 w-4" />}
              切分并向量化
            </button>
            {uploadInfo && <p className="mt-3 rounded-md bg-mist p-3 text-sm text-slate-700">{uploadInfo}</p>}
          </div>
        </aside>

        <section className="space-y-4">
          <div className="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
            <form onSubmit={onAsk} className="space-y-3">
              <div className="flex flex-col gap-3 md:flex-row">
                <textarea
                  className="min-h-24 flex-1 rounded-md border px-3 py-2 text-sm"
                  value={question}
                  onChange={(event) => setQuestion(event.target.value)}
                />
                <div className="w-full md:w-32">
                  <label className="text-xs font-medium text-slate-500">Top-K</label>
                  <input className="mt-1 w-full rounded-md border px-3 py-2" type="number" min={1} max={10} value={topK} onChange={(event) => setTopK(Number(event.target.value))} />
                </div>
              </div>
              <button className="flex items-center gap-2 rounded-md bg-coral px-4 py-2 text-sm font-medium text-white" type="submit" disabled={loading === "chat"}>
                {loading === "chat" ? <Loader2 className="h-4 w-4 animate-spin" /> : <MessageSquareText className="h-4 w-4" />}
                流式提问
              </button>
            </form>
            {error && <p className="mt-3 rounded-md border border-red-200 bg-red-50 p-3 text-sm text-red-700">{error}</p>}
          </div>

          <div className="grid gap-4 lg:grid-cols-[1fr_360px]">
            <article className="min-h-80 rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
              <h2 className="mb-3 text-base font-semibold">RAG 回答</h2>
              <div className="whitespace-pre-wrap text-sm leading-7 text-slate-800">{answer || "上传 sample_resume.pdf 后，可以开始提问。"}</div>
              {!!usage.total_tokens && (
                <p className="mt-4 text-xs text-slate-500">
                  Token usage: prompt {usage.prompt_tokens} · completion {usage.completion_tokens} · total {usage.total_tokens}
                </p>
              )}
            </article>
            <aside className="space-y-3">
              <h2 className="text-base font-semibold">命中的上下文片段</h2>
              {contexts.map((item) => (
                <div key={`${item.rank}-${item.score}`} className="rounded-lg border border-slate-200 bg-white p-4 text-sm shadow-sm">
                  <div className="mb-2 flex items-center justify-between">
                    <span className="font-medium">#{item.rank} {item.section}</span>
                    <span className="text-xs text-pine">score {item.score}</span>
                  </div>
                  <p className="text-slate-600">{item.snippet}</p>
                </div>
              ))}
            </aside>
          </div>
        </section>
      </section>
    </main>
  );
}
