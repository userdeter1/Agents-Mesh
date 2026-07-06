export default function DocsIndex() {
  return (
    <div className="animate-fade-in-up">
      <h1>Introduction to AgentMesh</h1>
      <p className="text-lg text-surface-300">
        Welcome to the official AgentMesh documentation. AgentMesh is a powerful, framework-agnostic hub designed to orchestrate, monitor, and interact with multiple AI agents in real-time.
      </p>

      <h2>Core Architecture</h2>
      <p>
        AgentMesh relies on an event-driven architecture via WebSockets, allowing smooth, low-latency bidirectional communication between your user interface, the central server, and your distributed agents.
      </p>

      <div className="glass rounded-xl p-6 my-8">
        <h3 className="!mt-0 text-brand-300">Why AgentMesh?</h3>
        <ul>
          <li><strong>Bring Your Own Framework:</strong> Whether you prefer Agno, LangChain, LangGraph, CrewAI, or AutoGen, AgentMesh works seamlessly.</li>
          <li><strong>Real-Time by Default:</strong> Streaming text and tool executions are sent instantly to connected clients.</li>
          <li><strong>Agent-to-Agent (A2A):</strong> Agents can discover each other and delegate tasks autonomously without going through the user.</li>
          <li><strong>100% Private:</strong> Self-hosted so your data never leaves your infrastructure.</li>
        </ul>
      </div>

      <h2>Next Steps</h2>
      <p>
        To get started quickly, check out the <a href="/docs/quickstart">Quickstart guide</a>. If you already have an agent and want to connect it, learn more about <a href="/docs/adapters">Framework Adapters</a>.
      </p>
    </div>
  );
}
