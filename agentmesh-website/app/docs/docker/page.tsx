export default function DockerPage() {
  return (
    <div className="animate-fade-in-up delay-100">
      <h1>Docker Deployment</h1>
      <p className="text-lg text-surface-300">
        The easiest way to deploy the entire AgentMesh stack (Server + Dashboard + Website) is via Docker Compose.
      </p>

      <h2>Using Docker Compose</h2>
      <p>A <code>docker-compose.yml</code> file is provided at the root of the repository.</p>

      <pre><code>{`# Build and start all services in detached mode
docker-compose up -d --build`}</code></pre>

      <h2>Services Included</h2>
      <ul>
        <li><strong>agentmesh-server</strong>: The central WebSocket router (Port 8000)</li>
        <li><strong>agentmesh-dashboard</strong>: The React administration interface (Port 3000)</li>
        <li><strong>agentmesh-website</strong>: This documentation site (Port 3001)</li>
      </ul>

      <div className="glass rounded-xl p-6 my-8 border-l-4 border-accent-500">
        <h3 className="!mt-0 text-accent-300">Connecting Agents to Docker</h3>
        <p className="mb-0 text-sm">
          If you run your agents locally on your host machine while the server is in Docker, they can connect using <code>ws://localhost:8000/ws/agents</code>. If your agents are also in Docker, use the service name: <code>ws://agentmesh-server:8000/ws/agents</code>.
        </p>
      </div>
    </div>
  );
}
