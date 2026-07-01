"use client";

import { useEffect, useState } from "react";
import { checkHealth } from "@/lib/api";
import AgentList from "@/components/AgentList";

export default function Home() {
  const [serverOk, setServerOk] = useState<boolean | null>(null);
  const [selectedAgentId, setSelectedAgentId] = useState<string | null>(null);

  useEffect(() => {
    checkHealth().then(setServerOk);
    const interval = setInterval(() => {
      checkHealth().then(setServerOk);
    }, 30_000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="h-screen flex flex-col bg-[#0a0a0f] text-gray-100">
      {/* Header with health indicator */}
      <header className="flex items-center justify-between px-5 py-3 border-b border-white/[0.06] bg-white/[0.02]">
        <h1 className="text-base font-semibold tracking-tight">
          AgentMesh Dashboard
        </h1>
        <div className="flex items-center gap-2 text-sm">
          <span
            className={`w-2.5 h-2.5 rounded-full ${
              serverOk === null
                ? "bg-gray-500"
                : serverOk
                  ? "bg-emerald-400"
                  : "bg-red-400"
            }`}
          />
          <span className="text-gray-400 text-xs">
            {serverOk === null
              ? "Checking…"
              : serverOk
                ? "Server connected"
                : "Server unreachable"}
          </span>
        </div>
      </header>

      {/* Main layout: agents list (left) + chat (right) */}
      <div className="flex flex-1 overflow-hidden">
        <aside className="w-72 border-r border-white/[0.06] flex flex-col">
          <div className="px-4 py-3 border-b border-white/[0.06]">
            <h2 className="text-xs font-semibold uppercase tracking-wider text-gray-500">
              Agents
            </h2>
          </div>
          <div className="flex-1 overflow-y-auto p-3">
            <AgentList
              selectedAgentId={selectedAgentId}
              onSelectAgent={setSelectedAgentId}
            />
          </div>
        </aside>

        <main className="flex-1 flex items-center justify-center">
          {selectedAgentId ? (
            <p className="text-sm text-gray-500">
              Chat with agent{" "}
              <code className="font-mono text-gray-400 bg-white/5 px-1.5 py-0.5 rounded">
                {selectedAgentId}
              </code>{" "}
              — coming soon (Issue #6)
            </p>
          ) : (
            <p className="text-sm text-gray-500">
              Select an agent to start chatting
            </p>
          )}
        </main>
      </div>
    </div>
  );
}
