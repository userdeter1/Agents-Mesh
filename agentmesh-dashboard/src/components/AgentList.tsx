"use client";

import { useEffect, useState, useCallback } from "react";
import { listAgents } from "@/lib/api";
import type { Agent } from "@/lib/api";
import AgentCard from "./AgentCard";

interface AgentListProps {
  selectedAgentId: string | null;
  onSelectAgent: (agentId: string) => void;
  searchQuery?: string;
}

export default function AgentList({
  selectedAgentId,
  onSelectAgent,
  searchQuery = "",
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
    fetchAgents();
    const interval = setInterval(fetchAgents, 3_000);
    return () => clearInterval(interval);
  }, [fetchAgents]);

  // Filter agents by search query
  const filtered = agents.filter((agent) => {
    if (!searchQuery.trim()) return true;
    const q = searchQuery.toLowerCase();
    return (
      agent.name.toLowerCase().includes(q) ||
      agent.id.toLowerCase().includes(q)
    );
  });

  /* ---------- Error state ---------- */
  if (error) {
    return (
      <div className="flex flex-col items-center justify-center h-full px-4 py-8 text-center animate-fade-in">
        <div className="w-12 h-12 rounded-2xl bg-red-500/10 border border-red-500/20 flex items-center justify-center mb-4">
          <svg
            className="w-6 h-6 text-red-400"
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
        <p className="text-xs text-gray-600 mt-2 leading-relaxed">
          Vérifiez que le serveur est lancé
          <br />
          et réessayez.
        </p>
      </div>
    );
  }

  /* ---------- Empty state ---------- */
  if (agents.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center h-full px-4 py-8 text-center animate-fade-in">
        <div className="w-12 h-12 rounded-2xl bg-white/[0.04] border border-white/[0.06] flex items-center justify-center mb-4">
          <svg
            className="w-6 h-6 text-gray-600"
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
        <p className="text-sm text-gray-400 font-medium">
          Aucun agent connecté
        </p>
        <p className="text-xs text-gray-600 mt-1">
          Lancez un agent pour le voir apparaître ici.
        </p>
      </div>
    );
  }

  /* ---------- No results for search ---------- */
  if (filtered.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center py-12 text-center animate-fade-in">
        <p className="text-sm text-gray-500">Aucun résultat</p>
        <p className="text-xs text-gray-600 mt-1">
          Essayez un autre terme de recherche.
        </p>
      </div>
    );
  }

  /* ---------- Agent list ---------- */
  return (
    <div className="flex flex-col gap-1.5 overflow-y-auto">
      {filtered.map((agent, i) => (
        <div
          key={agent.id}
          style={{ animationDelay: `${i * 50}ms` }}
          className="animate-fade-in"
        >
          <AgentCard
            agent={agent}
            isSelected={selectedAgentId === agent.id}
            onClick={() => onSelectAgent(agent.id)}
          />
        </div>
      ))}
    </div>
  );
}
