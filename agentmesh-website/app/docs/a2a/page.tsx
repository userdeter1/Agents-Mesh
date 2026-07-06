export default function A2APage() {
  return (
    <div className="animate-fade-in-up delay-100">
      <h1>Agent-to-Agent (A2A)</h1>
      <p className="text-lg text-surface-300">
        The true power of AgentMesh lies in letting agents communicate with each other autonomously.
      </p>

      <h2>How A2A Works</h2>
      <p>
        When an agent connects to the Mesh, it registers its capabilities. Other agents can query the central <strong>Registry</strong> to discover peers and delegate tasks.
      </p>

      <h3>Task Delegation Flow</h3>
      <ol>
        <li><strong>Discovery:</strong> Agent A asks the server: <em>"Who can write Python code?"</em></li>
        <li><strong>Routing:</strong> The server returns the ID of Agent B.</li>
        <li><strong>Delegation:</strong> Agent A sends a direct task payload to Agent B via the server's WebSocket router.</li>
        <li><strong>Execution:</strong> Agent B processes the task and streams the result back to Agent A.</li>
      </ol>

      <div className="glass rounded-xl p-6 my-8 border-l-4 border-brand-500">
        <h3 className="!mt-0 text-brand-300">Example</h3>
        <p className="mb-0 text-sm">
          Check out the <code>examples/delegating_agent.py</code> script in the repository to see a live example of a Manager agent assigning a research task to a Worker agent.
        </p>
      </div>
    </div>
  );
}
