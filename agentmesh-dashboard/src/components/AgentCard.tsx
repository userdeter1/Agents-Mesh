"use client";

import type { Agent } from "@/lib/api";

interface AgentCardProps {
  agent: Agent;
  isSelected: boolean;
  onClick: () => void;
}

/** Generate a consistent gradient based on agent name */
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

/** Get initials from agent name (max 2 chars) */
function getInitials(name: string): string {
  return name
    .split(/\s+/)
    .map((w) => w[0])
    .filter(Boolean)
    .slice(0, 2)
    .join("")
    .toUpperCase();
}

/** Format a relative time string */
function relativeTime(dateStr?: string): string {
  if (!dateStr) return "";
  const diff = Date.now() - new Date(dateStr).getTime();
  const seconds = Math.floor(diff / 1000);
  if (seconds < 10) return "à l'instant";
  if (seconds < 60) return `${seconds}s`;
  const minutes = Math.floor(seconds / 60);
  if (minutes < 60) return `${minutes}min`;
  const hours = Math.floor(minutes / 60);
  if (hours < 24) return `${hours}h`;
  const days = Math.floor(hours / 24);
  return `${days}j`;
}

export default function AgentCard({
  agent,
  isSelected,
  onClick,
}: AgentCardProps) {
  const statusConfig: Record<
    Agent["status"],
    { label: string; bg: string; text: string; border: string; dot: string }
  > = {
    private: {
      label: "Private",
      bg: "bg-violet-500/10",
      text: "text-violet-300",
      border: "border-violet-500/20",
      dot: "bg-violet-400",
    },
    shared: {
      label: "Shared",
      bg: "bg-sky-500/10",
      text: "text-sky-300",
      border: "border-sky-500/20",
      dot: "bg-sky-400",
    },
    sleep: {
      label: "Sleep",
      bg: "bg-amber-500/10",
      text: "text-amber-300",
      border: "border-amber-500/20",
      dot: "bg-amber-400",
    },
  };

  const st = statusConfig[agent.status];
  const gradient = nameToGradient(agent.name);
  const initials = getInitials(agent.name);
  const lastSeen = relativeTime(agent.last_activity_at || agent.last_heartbeat_at);

  return (
    <button
      type="button"
      onClick={onClick}
      className={`
        w-full text-left rounded-xl px-3 py-3
        transition-all duration-200 ease-out
        border group relative
        animate-fade-in
        ${
          isSelected
            ? "bg-indigo-500/[0.08] border-indigo-500/30 shadow-[0_0_24px_rgba(99,102,241,0.08)]"
            : "bg-white/[0.02] border-transparent hover:bg-white/[0.05] hover:border-white/[0.08]"
        }
      `}
    >
      <div className="flex items-center gap-3">
        {/* Avatar */}
        <div className="relative shrink-0">
          <div
            className={`w-9 h-9 rounded-xl bg-gradient-to-br ${gradient} flex items-center justify-center text-white text-xs font-bold shadow-lg`}
          >
            {initials}
          </div>
          {/* Online indicator */}
          <span
            className={`absolute -bottom-0.5 -right-0.5 w-3 h-3 rounded-full border-2 border-[#0a0b14] ${
              agent.is_online ? "bg-emerald-400" : "bg-gray-600"
            }`}
          >
            {agent.is_online && (
              <span className="absolute inset-0 rounded-full bg-emerald-400 animate-ping opacity-40" />
            )}
          </span>
        </div>

        {/* Name & meta */}
        <div className="flex-1 min-w-0">
          <div className="flex items-center justify-between gap-2">
            <span className="text-[13px] font-medium text-gray-100 truncate">
              {agent.name}
            </span>
            {lastSeen && (
              <span className="text-[10px] text-gray-600 shrink-0 tabular-nums">
                {lastSeen}
              </span>
            )}
          </div>
          <div className="flex items-center gap-2 mt-1">
            <span className="text-[11px] text-gray-500 font-mono truncate">
              {agent.id}
            </span>
            <span
              className={`text-[9px] font-semibold uppercase tracking-wider px-1.5 py-0.5 rounded-md border shrink-0 ${st.bg} ${st.text} ${st.border}`}
            >
              {st.label}
            </span>
          </div>
        </div>
      </div>
    </button>
  );
}
