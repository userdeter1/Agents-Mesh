export default function AGUIPage() {
  return (
    <div className="animate-fade-in-up delay-100">
      <h1>AGUI (Agentic GUI)</h1>
      <p className="text-lg text-surface-300">
        Moving beyond traditional text-based interfaces by letting agents generate dynamic UI components.
      </p>

      <h2>What is AGUI?</h2>
      <p>
        In standard AI chat interfaces, the AI responds with markdown text. With <strong>AGUI</strong>, agents can respond with structured data that the frontend renders as interactive React components (widgets).
      </p>

      <h2>How it works in AgentMesh</h2>
      <ol>
        <li>An agent decides to display a chart instead of a text table.</li>
        <li>It calls a tool or formats its output as a specific JSON payload via the Mesh WebSocket.</li>
        <li>The AgentMesh Dashboard intercepts this specific message type.</li>
        <li>The Dashboard renders the corresponding interactive widget (e.g., a BarChart, a Settings Form, or a Map).</li>
      </ol>
      
      <div className="glass rounded-xl p-6 my-8 border-l-4 border-purple-500">
        <h3 className="!mt-0 text-purple-300">The Future of Human-AI Interaction</h3>
        <p className="mb-0 text-sm">
          AGUI enables agents to build the exact UI the user needs in real-time, greatly increasing the bandwidth of information transferred between the AI and the Human.
        </p>
      </div>
    </div>
  );
}
