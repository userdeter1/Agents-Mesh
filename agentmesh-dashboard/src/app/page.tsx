"use client";

import { useEffect, useState } from "react";
import { checkHealth } from "@/lib/api";

export default function Home() {
  const [serverOk, setServerOk] = useState<boolean | null>(null);

  useEffect(() => {
    checkHealth().then(setServerOk);
    const interval = setInterval(() => {
      checkHealth().then(setServerOk);
    }, 30_000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="h-screen flex flex-col">
      {/* Header with health indicator */}
      <header className="flex items-center justify-between px-4 py-3 border-b border-gray-200">
        <h1 className="text-lg font-semibold">AgentMesh Dashboard</h1>
        <div className="flex items-center gap-2 text-sm">
          <span
            className={`w-3 h-3 rounded-full ${
              serverOk === null
                ? "bg-gray-400"
                : serverOk
                  ? "bg-green-500"
                  : "bg-red-500"
            }`}
          />
          <span>
            {serverOk === null
              ? "Checking…"
              : serverOk
                ? "Server connected"
                : "Server unreachable"}
          </span>
        </div>
      </header>

      {/* Main layout: agents list (left) + chat (right) */}
      <div className="flex flex-1">
        <aside className="w-64 border-r border-gray-200 p-4">
          <h2 className="text-sm font-semibold mb-2">Agents</h2>
          <p className="text-sm text-gray-500">Agent list placeholder (Issue #5)</p>
        </aside>

        <main className="flex-1 p-4">
          <p className="text-sm text-gray-500">Chat placeholder (Issue #6)</p>
        </main>
      </div>
    </div>
  );
}
