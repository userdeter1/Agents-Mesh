"use client";

import { useEffect, useState } from "react";
import { checkHealth } from "@/lib/api";
import AgentList from "@/components/AgentList";
import ChatPanel from "@/components/ChatPanel";

export default function Home() {
  const [serverOk, setServerOk] = useState<boolean | null>(null);
  const [selectedAgentId, setSelectedAgentId] = useState<string | null>(null);
  const [searchQuery, setSearchQuery] = useState("");

  useEffect(() => {
    checkHealth().then(setServerOk);
    const interval = setInterval(() => {
      checkHealth().then(setServerOk);
    }, 30_000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="h-screen flex relative" style={{ zIndex: 1 }}>
      {/* ── Sidebar ── */}
      <aside className="w-[300px] shrink-0 flex flex-col border-r border-white/[0.06] bg-white/[0.02]">
        {/* Logo & branding */}
        <div className="px-5 pt-5 pb-4">
          <div className="flex items-center gap-3 mb-1">
            {/* Mesh icon */}
            <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-indigo-500 to-violet-600 flex items-center justify-center shadow-lg shadow-indigo-500/20">
              <svg
                className="w-5 h-5 text-white"
                fill="none"
                viewBox="0 0 24 24"
                strokeWidth={1.5}
                stroke="currentColor"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  d="M9.813 15.904 9 18.75l-.813-2.846a4.5 4.5 0 0 0-3.09-3.09L2.25 12l2.846-.813a4.5 4.5 0 0 0 3.09-3.09L9 5.25l.813 2.846a4.5 4.5 0 0 0 3.09 3.09L15.75 12l-2.846.813a4.5 4.5 0 0 0-3.09 3.09ZM18.259 8.715 18 9.75l-.259-1.035a3.375 3.375 0 0 0-2.455-2.456L14.25 6l1.036-.259a3.375 3.375 0 0 0 2.455-2.456L18 2.25l.259 1.035a3.375 3.375 0 0 0 2.455 2.456L21.75 6l-1.036.259a3.375 3.375 0 0 0-2.455 2.456ZM16.894 20.567 16.5 21.75l-.394-1.183a2.25 2.25 0 0 0-1.423-1.423L13.5 18.75l1.183-.394a2.25 2.25 0 0 0 1.423-1.423l.394-1.183.394 1.183a2.25 2.25 0 0 0 1.423 1.423l1.183.394-1.183.394a2.25 2.25 0 0 0-1.423 1.423Z"
                />
              </svg>
            </div>
            <div>
              <h1 className="text-[15px] font-semibold tracking-tight text-white">
                AgentMesh
              </h1>
              <p className="text-[11px] text-gray-500 font-medium tracking-wide">
                Agent Orchestration
              </p>
            </div>
          </div>
        </div>

        {/* Server status */}
        <div className="px-5 pb-3">
          <div className="flex items-center gap-2 px-3 py-2 rounded-lg bg-white/[0.03] border border-white/[0.06]">
            <span className="relative flex h-2 w-2 shrink-0">
              {serverOk && (
                <span className="absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-50 animate-ping" />
              )}
              <span
                className={`relative inline-flex h-2 w-2 rounded-full ${
                  serverOk === null
                    ? "bg-gray-500"
                    : serverOk
                      ? "bg-emerald-400"
                      : "bg-red-400"
                }`}
              />
            </span>
            <span className="text-[11px] font-medium text-gray-400">
              {serverOk === null
                ? "Connexion…"
                : serverOk
                  ? "Serveur connecté"
                  : "Serveur injoignable"}
            </span>
          </div>
        </div>

        {/* Search */}
        <div className="px-5 pb-3">
          <div className="relative">
            <svg
              className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-500"
              fill="none"
              viewBox="0 0 24 24"
              strokeWidth={1.5}
              stroke="currentColor"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                d="m21 21-5.197-5.197m0 0A7.5 7.5 0 1 0 5.196 5.196a7.5 7.5 0 0 0 10.607 10.607Z"
              />
            </svg>
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Rechercher un agent…"
              className="w-full bg-white/[0.04] border border-white/[0.08] rounded-xl pl-9 pr-3 py-2 text-[13px] text-gray-200 placeholder-gray-600 outline-none focus:border-indigo-500/40 focus:bg-white/[0.06] transition-all duration-200"
            />
          </div>
        </div>

        {/* Agent list header */}
        <div className="px-5 pt-1 pb-2 flex items-center justify-between">
          <h2 className="text-[11px] font-semibold uppercase tracking-widest text-gray-500">
            Agents
          </h2>
        </div>

        {/* Agent list */}
        <div className="flex-1 overflow-y-auto px-3 pb-3">
          <AgentList
            selectedAgentId={selectedAgentId}
            onSelectAgent={setSelectedAgentId}
            searchQuery={searchQuery}
          />
        </div>
      </aside>

      {/* ── Main content ── */}
      <main className="flex-1 flex overflow-hidden">
        <ChatPanel agentId={selectedAgentId} />
      </main>
    </div>
  );
}
