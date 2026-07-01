"use client";

import { useState, useRef, useEffect, useCallback } from "react";
import { streamChat } from "@/lib/api";
import type { AGUIEvent } from "@/lib/api";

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
// Component
// ---------------------------------------------------------------------------

export default function ChatPanel({ agentId }: ChatPanelProps) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [isStreaming, setIsStreaming] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  // Auto-scroll to bottom when messages change
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  // Reset conversation when switching agents
  useEffect(() => {
    setMessages([]);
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
  // SSE event handler — uses functional state updates so the callback
  // doesn't need `messages` in its closure (avoids stale closures).
  // ------------------------------------------------------------------
  const handleEvent = useCallback((event: AGUIEvent) => {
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
            content: `🔧 Utilise l'outil : ${(event.toolCallName as string) || "inconnu"}`,
          },
        ]);
        break;

      case "TOOL_CALL_RESULT":
        // Optional for MVP — show result discretely if present
        if (event.content) {
          setMessages((prev) => [
            ...prev,
            {
              id: crypto.randomUUID(),
              role: "tool",
              content: `↩ Résultat : ${String(event.content)}`,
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
            content: `Erreur : ${(event.message as string) || "Erreur inconnue"}`,
          },
        ]);
        break;

      // RUN_STARTED, RUN_FINISHED — no UI action needed
      default:
        break;
    }
  }, []);

  // ------------------------------------------------------------------
  // Send message
  // ------------------------------------------------------------------
  const sendMessage = useCallback(async () => {
    const text = input.trim();
    if (!text || !agentId || isStreaming) return;

    // Add user bubble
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
              ? `Erreur de connexion : ${err.message}`
              : "Erreur de connexion inconnue",
        },
      ]);
    } finally {
      setIsStreaming(false);
    }
  }, [input, agentId, isStreaming, handleEvent]);

  // ------------------------------------------------------------------
  // No agent selected — empty state
  // ------------------------------------------------------------------
  if (!agentId) {
    return (
      <div className="flex-1 flex flex-col items-center justify-center text-center px-8">
        <div className="w-14 h-14 rounded-2xl bg-white/5 flex items-center justify-center mb-4">
          <svg
            className="w-7 h-7 text-gray-600"
            fill="none"
            viewBox="0 0 24 24"
            strokeWidth={1.2}
            stroke="currentColor"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              d="M8.625 12a.375.375 0 1 1-.75 0 .375.375 0 0 1 .75 0Zm0 0H8.25m4.125 0a.375.375 0 1 1-.75 0 .375.375 0 0 1 .75 0Zm0 0H12m4.125 0a.375.375 0 1 1-.75 0 .375.375 0 0 1 .75 0Zm0 0h-.375M21 12c0 4.556-4.03 8.25-9 8.25a9.764 9.764 0 0 1-2.555-.337A5.972 5.972 0 0 1 5.41 20.97a5.969 5.969 0 0 1-.474-.065 4.48 4.48 0 0 0 .978-2.025c.09-.457-.133-.901-.467-1.226C3.93 16.178 3 14.189 3 12c0-4.556 4.03-8.25 9-8.25s9 3.694 9 8.25Z"
            />
          </svg>
        </div>
        <p className="text-sm text-gray-400 font-medium">
          Sélectionnez un agent
        </p>
        <p className="text-xs text-gray-600 mt-1">
          Choisissez un agent dans la liste pour démarrer une conversation
        </p>
      </div>
    );
  }

  // ------------------------------------------------------------------
  // Chat UI
  // ------------------------------------------------------------------
  return (
    <div className="flex-1 flex flex-col overflow-hidden">
      {/* Messages area */}
      <div className="flex-1 overflow-y-auto px-6 py-4 space-y-3">
        {messages.length === 0 && (
          <div className="flex items-center justify-center h-full">
            <p className="text-sm text-gray-600">
              Envoyez un message pour commencer la conversation
            </p>
          </div>
        )}

        {messages.map((msg) => (
          <div
            key={msg.id}
            className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}
          >
            {/* User bubble */}
            {msg.role === "user" && (
              <div className="max-w-[75%] rounded-2xl rounded-br-md px-4 py-2.5 bg-indigo-600/80 text-sm text-white">
                {msg.content}
              </div>
            )}

            {/* Assistant bubble */}
            {msg.role === "assistant" && (
              <div className="max-w-[75%] rounded-2xl rounded-bl-md px-4 py-2.5 bg-white/[0.06] border border-white/[0.08] text-sm text-gray-200">
                {msg.content || (
                  <span className="inline-flex gap-1">
                    <span className="w-1.5 h-1.5 rounded-full bg-gray-400 animate-bounce [animation-delay:-0.3s]" />
                    <span className="w-1.5 h-1.5 rounded-full bg-gray-400 animate-bounce [animation-delay:-0.15s]" />
                    <span className="w-1.5 h-1.5 rounded-full bg-gray-400 animate-bounce" />
                  </span>
                )}
                {msg.streaming && msg.content && (
                  <span className="inline-block w-1.5 h-4 ml-0.5 bg-gray-400 animate-pulse align-text-bottom" />
                )}
              </div>
            )}

            {/* Tool call indicator */}
            {msg.role === "tool" && (
              <div className="max-w-[75%] rounded-xl px-3 py-1.5 bg-amber-500/10 border border-amber-500/20 text-xs text-amber-300/80 font-mono">
                {msg.content}
              </div>
            )}

            {/* Error bubble */}
            {msg.role === "error" && (
              <div className="max-w-[75%] rounded-xl px-4 py-2.5 bg-red-500/10 border border-red-500/20 text-sm text-red-400">
                {msg.content}
              </div>
            )}
          </div>
        ))}
        <div ref={bottomRef} />
      </div>

      {/* Input bar */}
      <div className="border-t border-white/[0.06] px-4 py-3 bg-white/[0.02]">
        <form
          onSubmit={(e) => {
            e.preventDefault();
            sendMessage();
          }}
          className="flex items-center gap-2"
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
            className="flex-1 bg-white/[0.05] border border-white/[0.08] rounded-xl px-4 py-2.5 text-sm text-gray-100 placeholder-gray-500 outline-none focus:border-indigo-500/50 focus:ring-1 focus:ring-indigo-500/30 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
          />
          <button
            type="submit"
            disabled={isStreaming || !input.trim()}
            className="shrink-0 w-10 h-10 rounded-xl bg-indigo-600 hover:bg-indigo-500 disabled:bg-white/[0.06] disabled:text-gray-600 flex items-center justify-center text-white transition-colors"
          >
            <svg
              className="w-4.5 h-4.5"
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
