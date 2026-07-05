"use client";

import { useEffect, useState, useCallback } from "react";
import { listAgents } from "@/lib/api";
import type { Agent } from "@/lib/api";
import AgentCard from "./AgentCard";

interface AgentListProps {
  selectedAgentId: string | null;
  onSelectAgent: (agentId: string) => void;
}

export default function AgentList({
  selectedAgentId,
  onSelectAgent,
}: AgentListProps) {
  const [agents, setAgents] = useState<Agent[]>([]);
  const [error, setError] = useState<string | null>(null);

  const fetchAgents = useCallback(async () => {
    try {
      const data = await listAgents();
      setAgents(data);
      setError(null);
    } catch {
      setError("Impossible de contacter le serveur AgentMesh");
    }
  }, []);

  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect
    fetchAgents();
    const interval = setInterval(fetchAgents, 3_000);
    return () => clearInterval(interval);
  }, [fetchAgents]);

  /* ---------- Error state ---------- */
  if (error) {
    return (
      <div className="flex flex-col items-center justify-center h-full px-4 py-8 text-center">
        <div className="w-10 h-10 rounded-full bg-red-500/10 flex items-center justify-center mb-3">
          <svg
            className="w-5 h-5 text-red-400"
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
        </div>
        <p className="text-sm text-red-400 font-medium">{error}</p>
        <p className="text-xs text-gray-500 mt-1">
          Vérifiez que le serveur est lancé et réessayez.
        </p>
      </div>
    );
  }

  /* ---------- Empty state ---------- */
  if (agents.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center h-full px-4 py-8 text-center">
        <div className="w-10 h-10 rounded-full bg-white/5 flex items-center justify-center mb-3">
          <svg
            className="w-5 h-5 text-gray-500"
            fill="none"
            viewBox="0 0 24 24"
            strokeWidth={1.5}
            stroke="currentColor"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              d="M15.75 6a3.75 3.75 0 1 1-7.5 0 3.75 3.75 0 0 1 7.5 0ZM4.501 20.118a7.5 7.5 0 0 1 14.998 0A17.933 17.933 0 0 1 12 21.75c-2.676 0-5.216-.584-7.499-1.632Z"
            />
          </svg>
        </div>
        <p className="text-sm text-gray-400">Aucun agent connecté</p>
        <p className="text-xs text-gray-600 mt-1">
          Lancez un agent pour le voir apparaître ici.
        </p>
      </div>
    );
  }

  /* ---------- Agent list ---------- */
  return (
    <div className="flex flex-col gap-2 overflow-y-auto">
      {agents.map((agent) => (
        <AgentCard
          key={agent.id}
          agent={agent}
          isSelected={selectedAgentId === agent.id}
          onClick={() => onSelectAgent(agent.id)}
        />
      ))}
    </div>
  );
}
