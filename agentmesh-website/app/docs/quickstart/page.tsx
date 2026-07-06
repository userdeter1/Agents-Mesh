export default function QuickstartPage() {
  return (
    <div className="animate-fade-in-up delay-100">
      <h1>Quickstart</h1>
      <p className="text-lg text-surface-300">
        Get AgentMesh running locally in less than 5 minutes.
      </p>

      <h2>Prerequisites</h2>
      <ul>
        <li><strong>Python 3.10+</strong></li>
        <li><strong>uv</strong> (Recommended package manager)</li>
        <li><strong>Node.js 18+</strong> (for the dashboard)</li>
      </ul>

      <h2>1. Installation</h2>
      <p>Clone the repository and install the main dependencies:</p>
      <pre><code>uv sync</code></pre>

      <h2>2. Start the Server</h2>
      <p>The server centralizes WebSocket connections and exposes the frontend API:</p>
      <pre><code>uv run uvicorn agentmesh_server.main:app --reload</code></pre>

      <h2>3. Start Agents (Demo)</h2>
      <p>In new terminals, start the example agents to register them with the central server:</p>
      <pre><code>{`# Main agent
uv run python examples/simple_agent.py

# Second agent (to observe A2A discovery and routing)
uv run python examples/second_agent.py`}</code></pre>

      <h2>4. Open the Dashboard</h2>
      <p>The dashboard provides a monitoring interface for your fleet and allows direct interaction with connected agents.</p>
      <pre><code>{`cd agentmesh-dashboard
npm install
npm run dev`}</code></pre>
      <p>Then access the interface at <strong>http://localhost:3000</strong>.</p>
    </div>
  );
}
