"use client";

import type { Agent } from "@/lib/api";

interface AgentCardProps {
  agent: Agent;
  isSelected: boolean;
  onClick: () => void;
}

export default function AgentCard({
  agent,
  isSelected,
  onClick,
}: AgentCardProps) {
  const statusLabel: Record<Agent["status"], string> = {
    private: "Private",
    shared: "Shared",
    sleep: "Sleep",
  };

  const statusColor: Record<Agent["status"], string> = {
    private: "bg-violet-500/20 text-violet-300 border-violet-500/30",
    shared: "bg-sky-500/20 text-sky-300 border-sky-500/30",
    sleep: "bg-amber-500/20 text-amber-300 border-amber-500/30",
  };

  return (
    <button
      type="button"
      onClick={onClick}
      className={`
        w-full text-left rounded-xl px-3.5 py-3
        transition-all duration-200 ease-out
        border
        group
        ${
          isSelected
            ? "bg-white/10 border-white/20 shadow-lg shadow-white/5"
            : "bg-white/[0.03] border-white/[0.06] hover:bg-white/[0.07] hover:border-white/10"
        }
      `}
    >
      {/* Top row: online dot + name */}
      <div className="flex items-center gap-2.5 mb-1.5">
        <span className="relative flex h-2.5 w-2.5 shrink-0">
          {agent.is_online && (
            <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-emerald-400 opacity-60" />
          )}
          <span
            className={`relative inline-flex h-2.5 w-2.5 rounded-full ${
              agent.is_online ? "bg-emerald-400" : "bg-gray-500"
            }`}
          />
        </span>
        <span className="font-medium text-sm text-gray-100 truncate">
          {agent.name}
        </span>
      </div>

      {/* ID + status badge */}
      <div className="flex items-center justify-between ml-5">
        <span className="text-[11px] text-gray-500 font-mono truncate mr-2">
          {agent.id}
        </span>
        <span
          className={`text-[10px] font-semibold uppercase tracking-wider px-1.5 py-0.5 rounded border ${statusColor[agent.status]}`}
        >
          {statusLabel[agent.status]}
        </span>
      </div>
    </button>
  );
}
