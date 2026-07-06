"use client";

import { useState, useRef, useEffect, useCallback } from "react";
import { streamChat, listAgents } from "@/lib/api";
import type { AGUIEvent, Agent } from "@/lib/api";

// ---------------------------------------------------------------------------
// Types
// ---------------------------------------------------------------------------

interface ChatMessage {
  id: string;
  role: "user" | "assistant" | "tool" | "error";
  content: string;
  /** True while the assistant is still streaming content into this bubble */
  streaming?: boolean;
}

interface ChatPanelProps {
  agentId: string | null;
}

// ---------------------------------------------------------------------------
// Helpers
// ---------------------------------------------------------------------------

function nameToGradient(name: string): string {
  const gradients = [
    "from-indigo-500 to-violet-600",
    "from-cyan-500 to-blue-600",
    "from-emerald-500 to-teal-600",
    "from-rose-500 to-pink-600",
    "from-amber-500 to-orange-600",
    "from-fuchsia-500 to-purple-600",
    "from-sky-500 to-indigo-600",
    "from-lime-500 to-green-600",
  ];
  let hash = 0;
  for (let i = 0; i < name.length; i++) {
    hash = name.charCodeAt(i) + ((hash << 5) - hash);
  }
  return gradients[Math.abs(hash) % gradients.length];
}

function getInitials(name: string): string {
  return name
    .split(/\s+/)
    .map((w) => w[0])
    .filter(Boolean)
    .slice(0, 2)
    .join("")
    .toUpperCase();
}

// ---------------------------------------------------------------------------
// Component
// ---------------------------------------------------------------------------

export default function ChatPanel({ agentId }: ChatPanelProps) {
  const [histories, setHistories] = useState<Record<string, ChatMessage[]>>({});
  const messages = agentId ? histories[agentId] || [] : [];
  const [input, setInput] = useState("");
  const [isStreaming, setIsStreaming] = useState(false);
  const [agentInfo, setAgentInfo] = useState<Agent | null>(null);
  const bottomRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  const setMessages = useCallback(
    (updater: React.SetStateAction<ChatMessage[]>) => {
      if (!agentId) return;
      setHistories((prev) => {
        const current = prev[agentId] || [];
        const next = typeof updater === "function" ? updater(current) : updater;
        return { ...prev, [agentId]: next };
      });
    },
    [agentId]
  );

  // Fetch agent info when agent changes
  useEffect(() => {
    if (!agentId) {
      setAgentInfo(null);
      return;
    }
    listAgents().then((agents) => {
      const found = agents.find((a) => a.id === agentId);
      setAgentInfo(found || null);
    });
  }, [agentId]);

  // Auto-scroll to bottom when messages change
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  // Reset input state when switching agents
  useEffect(() => {
    setInput("");
    setIsStreaming(false);
  }, [agentId]);

  // Focus input when agent is selected and not streaming
  useEffect(() => {
    if (agentId && !isStreaming) {
      inputRef.current?.focus();
    }
  }, [agentId, isStreaming]);

  // ------------------------------------------------------------------
  // SSE event handler
  // ------------------------------------------------------------------
  const handleEvent = useCallback(
    (event: AGUIEvent) => {
      switch (event.type) {
        case "TEXT_MESSAGE_START":
          setMessages((prev) => [
            ...prev,
            {
              id: (event.messageId as string) || crypto.randomUUID(),
              role: "assistant",
              content: "",
              streaming: true,
            },
          ]);
          break;

        case "TEXT_MESSAGE_CONTENT":
          setMessages((prev) => {
            const updated = [...prev];
            const last = updated[updated.length - 1];
            if (last && last.role === "assistant" && last.streaming) {
              updated[updated.length - 1] = {
                ...last,
                content: last.content + ((event.delta as string) || ""),
              };
            }
            return updated;
          });
          break;

        case "TEXT_MESSAGE_END":
          setMessages((prev) => {
            const updated = [...prev];
            const last = updated[updated.length - 1];
            if (last && last.role === "assistant") {
              updated[updated.length - 1] = { ...last, streaming: false };
            }
            return updated;
          });
          break;

        case "TOOL_CALL_START":
          setMessages((prev) => [
            ...prev,
            {
              id: crypto.randomUUID(),
              role: "tool",
              content: `🔧 ${(event.toolCallName as string) || "outil"}`,
            },
          ]);
          break;

        case "TOOL_CALL_RESULT":
          if (event.content) {
            setMessages((prev) => [
              ...prev,
              {
                id: crypto.randomUUID(),
                role: "tool",
                content: `↩ ${String(event.content)}`,
              },
            ]);
          }
          break;

        case "RUN_ERROR":
          setMessages((prev) => [
            ...prev,
            {
              id: crypto.randomUUID(),
              role: "error",
              content: (event.message as string) || "Erreur inconnue",
            },
          ]);
          break;

        default:
          break;
      }
    },
    [setMessages]
  );

  // ------------------------------------------------------------------
  // Send message
  // ------------------------------------------------------------------
  const sendMessage = useCallback(async () => {
    const text = input.trim();
    if (!text || !agentId || isStreaming) return;

    setMessages((prev) => [
      ...prev,
      { id: crypto.randomUUID(), role: "user", content: text },
    ]);
    setInput("");
    setIsStreaming(true);

    try {
      await streamChat(agentId, text, handleEvent);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        {
          id: crypto.randomUUID(),
          role: "error",
          content:
            err instanceof Error
              ? `Connexion perdue : ${err.message}`
              : "Erreur de connexion inconnue",
        },
      ]);
    } finally {
      setIsStreaming(false);
    }
  }, [input, agentId, isStreaming, handleEvent, setMessages]);

  // ------------------------------------------------------------------
  // No agent selected — empty state
  // ------------------------------------------------------------------
  if (!agentId) {
    return (
      <div className="flex-1 flex flex-col items-center justify-center text-center px-8 animate-fade-in">
        <div className="w-20 h-20 rounded-3xl bg-gradient-to-br from-indigo-500/10 to-violet-500/10 border border-indigo-500/10 flex items-center justify-center mb-6">
          <svg
            className="w-10 h-10 text-indigo-400/60"
            fill="none"
            viewBox="0 0 24 24"
            strokeWidth={1}
            stroke="currentColor"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              d="M8.625 12a.375.375 0 1 1-.75 0 .375.375 0 0 1 .75 0Zm0 0H8.25m4.125 0a.375.375 0 1 1-.75 0 .375.375 0 0 1 .75 0Zm0 0H12m4.125 0a.375.375 0 1 1-.75 0 .375.375 0 0 1 .75 0Zm0 0h-.375M21 12c0 4.556-4.03 8.25-9 8.25a9.764 9.764 0 0 1-2.555-.337A5.972 5.972 0 0 1 5.41 20.97a5.969 5.969 0 0 1-.474-.065 4.48 4.48 0 0 0 .978-2.025c.09-.457-.133-.901-.467-1.226C3.93 16.178 3 14.189 3 12c0-4.556 4.03-8.25 9-8.25s9 3.694 9 8.25Z"
            />
          </svg>
        </div>
        <p className="text-base font-medium text-gray-300 mb-1">
          Sélectionnez un agent
        </p>
        <p className="text-sm text-gray-600 max-w-xs">
          Choisissez un agent dans la barre latérale pour démarrer une
          conversation
        </p>
      </div>
    );
  }

  // ------------------------------------------------------------------
  // Chat UI
  // ------------------------------------------------------------------
  const gradient = agentInfo ? nameToGradient(agentInfo.name) : "from-gray-500 to-gray-600";
  const initials = agentInfo ? getInitials(agentInfo.name) : "?";

  return (
    <div className="flex-1 flex flex-col overflow-hidden">
      {/* Chat header — agent info */}
      <div className="shrink-0 px-6 py-3.5 border-b border-white/[0.06] bg-white/[0.02] flex items-center gap-3">
        <div
          className={`w-8 h-8 rounded-lg bg-gradient-to-br ${gradient} flex items-center justify-center text-white text-xs font-bold shadow-md`}
        >
          {initials}
        </div>
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2">
            <h2 className="text-sm font-semibold text-gray-100 truncate">
              {agentInfo?.name || agentId}
            </h2>
            {agentInfo && (
              <span
                className={`text-[9px] font-semibold uppercase tracking-wider px-1.5 py-0.5 rounded-md border ${
                  agentInfo.status === "private"
                    ? "bg-violet-500/10 text-violet-300 border-violet-500/20"
                    : agentInfo.status === "shared"
                      ? "bg-sky-500/10 text-sky-300 border-sky-500/20"
                      : "bg-amber-500/10 text-amber-300 border-amber-500/20"
                }`}
              >
                {agentInfo.status}
              </span>
            )}
          </div>
          {agentInfo?.description && (
            <p className="text-[11px] text-gray-500 truncate mt-0.5">
              {agentInfo.description}
            </p>
          )}
        </div>
        {/* Online indicator */}
        {agentInfo && (
          <div className="flex items-center gap-1.5">
            <span
              className={`w-2 h-2 rounded-full ${
                agentInfo.is_online ? "bg-emerald-400 glow-online" : "bg-gray-600"
              }`}
            />
            <span className="text-[11px] text-gray-500">
              {agentInfo.is_online ? "En ligne" : "Hors ligne"}
            </span>
          </div>
        )}
      </div>

      {/* Messages area */}
      <div className="flex-1 overflow-y-auto px-6 py-5 space-y-3">
        {messages.length === 0 && (
          <div className="flex flex-col items-center justify-center h-full animate-fade-in">
            <div className="w-16 h-16 rounded-2xl bg-gradient-to-br from-indigo-500/10 to-violet-500/10 border border-indigo-500/10 flex items-center justify-center mb-4">
              <div
                className={`w-10 h-10 rounded-xl bg-gradient-to-br ${gradient} flex items-center justify-center text-white text-sm font-bold`}
              >
                {initials}
              </div>
            </div>
            <p className="text-sm text-gray-400 font-medium mb-1">
              Discutez avec {agentInfo?.name || "l'agent"}
            </p>
            <p className="text-xs text-gray-600">
              Envoyez un message pour commencer
            </p>
          </div>
        )}

        {messages.map((msg) => (
          <div
            key={msg.id}
            className={`flex animate-slide-up ${
              msg.role === "user" ? "justify-end" : "justify-start"
            }`}
          >
            {/* User bubble */}
            {msg.role === "user" && (
              <div className="max-w-[70%] rounded-2xl rounded-br-md px-4 py-2.5 bg-gradient-to-r from-indigo-600 to-indigo-500 text-sm text-white shadow-lg shadow-indigo-500/10">
                {msg.content}
              </div>
            )}

            {/* Assistant bubble */}
            {msg.role === "assistant" && (
              <div className="max-w-[70%] rounded-2xl rounded-bl-md px-4 py-2.5 glass text-sm text-gray-200 leading-relaxed">
                {msg.content || (
                  <span className="inline-flex gap-1 py-1">
                    <span className="w-1.5 h-1.5 rounded-full bg-indigo-400 animate-bounce [animation-delay:-0.3s]" />
                    <span className="w-1.5 h-1.5 rounded-full bg-indigo-400 animate-bounce [animation-delay:-0.15s]" />
                    <span className="w-1.5 h-1.5 rounded-full bg-indigo-400 animate-bounce" />
                  </span>
                )}
                {msg.streaming && msg.content && (
                  <span className="inline-block w-1.5 h-4 ml-0.5 bg-indigo-400 animate-pulse align-text-bottom rounded-sm" />
                )}
              </div>
            )}

            {/* Tool call indicator (Hidden per user request) */}
            {/*
            {msg.role === "tool" && (
              <div className="max-w-[70%] rounded-xl px-3 py-1.5 bg-amber-500/[0.06] border border-amber-500/15 text-[11px] text-amber-300/80 font-mono">
                {msg.content}
              </div>
            )}
            */}

            {/* Error bubble */}
            {msg.role === "error" && (
              <div className="max-w-[70%] rounded-xl px-4 py-2.5 bg-red-500/[0.06] border border-red-500/15 text-sm text-red-400 flex items-start gap-2">
                <svg
                  className="w-4 h-4 shrink-0 mt-0.5"
                  fill="none"
                  viewBox="0 0 24 24"
                  strokeWidth={1.5}
                  stroke="currentColor"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    d="M12 9v3.75m9-.75a9 9 0 1 1-18 0 9 9 0 0 1 18 0Zm-9 3.75h.008v.008H12v-.008Z"
                  />
                </svg>
                <span>{msg.content}</span>
              </div>
            )}
          </div>
        ))}
        <div ref={bottomRef} />
      </div>

      {/* Input bar */}
      <div className="shrink-0 border-t border-white/[0.06] px-5 py-3.5 bg-white/[0.02]">
        <form
          onSubmit={(e) => {
            e.preventDefault();
            sendMessage();
          }}
          className="flex items-center gap-3"
        >
          <input
            ref={inputRef}
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            disabled={isStreaming}
            placeholder={
              isStreaming ? "Réponse en cours…" : "Écrivez un message…"
            }
            className="flex-1 glass rounded-xl px-4 py-2.5 text-sm text-gray-100 placeholder-gray-600 outline-none focus:border-indigo-500/40 focus:shadow-[0_0_0_1px_rgba(99,102,241,0.2)] transition-all duration-200 disabled:opacity-40 disabled:cursor-not-allowed"
          />
          <button
            type="submit"
            disabled={isStreaming || !input.trim()}
            className="shrink-0 w-10 h-10 rounded-xl bg-gradient-to-r from-indigo-600 to-violet-600 hover:from-indigo-500 hover:to-violet-500 disabled:from-gray-800 disabled:to-gray-800 disabled:text-gray-600 flex items-center justify-center text-white transition-all duration-200 shadow-lg shadow-indigo-500/20 disabled:shadow-none"
          >
            <svg
              className="w-4 h-4"
              fill="none"
              viewBox="0 0 24 24"
              strokeWidth={2}
              stroke="currentColor"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                d="M6 12 3.269 3.125A59.769 59.769 0 0 1 21.485 12 59.768 59.768 0 0 1 3.27 20.875L5.999 12Zm0 0h7.5"
              />
            </svg>
          </button>
        </form>
      </div>
    </div>
  );
}
