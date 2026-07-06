export default function ConfigPage() {
  return (
    <div className="animate-fade-in-up delay-100">
      <h1>Configuration</h1>
      <p className="text-lg text-surface-300">
        Configure the AgentMesh server and SDK using environment variables.
      </p>

      <h2>Server Variables</h2>
      <table>
        <thead>
          <tr>
            <th>Variable</th>
            <th>Default</th>
            <th>Description</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><code>PORT</code></td>
            <td><code>8000</code></td>
            <td>The port the central FastAPI server listens on.</td>
          </tr>
          <tr>
            <td><code>HOST</code></td>
            <td><code>0.0.0.0</code></td>
            <td>The host interface binding.</td>
          </tr>
          <tr>
            <td><code>DATABASE_URL</code></td>
            <td><code>sqlite:///./mesh.db</code></td>
            <td>Connection string for the registry database.</td>
          </tr>
        </tbody>
      </table>

      <h2>SDK Variables (Agents)</h2>
      <p>When running your agent scripts, you can point them to the central server using:</p>
      <pre><code>{`# Tell the agent where to connect
AGENTMESH_URL=ws://localhost:8000/ws/agents
`}</code></pre>
    </div>
  );
}
