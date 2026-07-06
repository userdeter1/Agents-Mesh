export default function WebSocketPage() {
  return (
    <div className="animate-fade-in-up delay-100">
      <h1>WebSockets Transport</h1>
      <p className="text-lg text-surface-300">
        AgentMesh relies on WebSockets for real-time, low-latency communication instead of traditional HTTP polling.
      </p>
      
      <h2>Why WebSockets?</h2>
      <p>
        AI agents generate output in chunks (streaming). Waiting for a full HTTP request to finish ruins the user experience. By utilizing full-duplex WebSocket connections, AgentMesh can stream:
      </p>
      <ul>
        <li>Text chunks as they are generated.</li>
        <li>Tool execution status (starting, parameters, results).</li>
        <li>Live Agent Status changes (Private, Shared, Working).</li>
      </ul>

      <h2>The Routing Layer</h2>
      <p>
        The central AgentMesh server acts as a WebSocket Router. When a client (like the Dashboard) or another agent wants to talk to <em>Agent B</em>, it sends a payload to the server. The server instantly pushes that payload down the persistent WebSocket connection of <em>Agent B</em>.
      </p>
    </div>
  );
}
