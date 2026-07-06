import React from "react";

export default function DocsLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <div className="container mx-auto flex flex-col md:flex-row px-4 sm:px-6 lg:px-8 py-8 gap-8">
      {/* Sidebar Navigation */}
      <aside className="w-full md:w-64 shrink-0">
        <div className="sticky top-24">
          <h3 className="mb-4 text-sm font-bold uppercase tracking-wider text-surface-400">Documentation</h3>
          <nav className="flex flex-col gap-2">
            <a href="/docs" className="text-sm font-medium text-surface-200 hover:text-brand-400">Introduction</a>
            <a href="/docs/quickstart" className="text-sm font-medium text-surface-200 hover:text-brand-400">Quickstart</a>
            
            <h4 className="mt-4 mb-2 text-xs font-bold uppercase tracking-wider text-surface-500">Core Concepts</h4>
            <a href="/docs/adapters" className="text-sm font-medium text-surface-200 hover:text-brand-400">Framework Adapters</a>
            <a href="/docs/a2a" className="text-sm font-medium text-surface-200 hover:text-brand-400">Agent-to-Agent (A2A)</a>
            <a href="/docs/websocket" className="text-sm font-medium text-surface-200 hover:text-brand-400">WebSockets</a>
            <a href="/docs/agui" className="text-sm font-medium text-surface-200 hover:text-brand-400">AGUI</a>
            <a href="/docs/states" className="text-sm font-medium text-surface-200 hover:text-brand-400">Agent States</a>
            
            <h4 className="mt-4 mb-2 text-xs font-bold uppercase tracking-wider text-surface-500">Deployment</h4>
            <a href="/docs/config" className="text-sm font-medium text-surface-200 hover:text-brand-400">Configuration</a>
            <a href="/docs/docker" className="text-sm font-medium text-surface-200 hover:text-brand-400">Docker</a>
          </nav>
        </div>
      </aside>

      {/* Main Content Area */}
      <main className="flex-1 min-w-0 prose prose-invert max-w-3xl">
        {children}
      </main>
    </div>
  );
}
