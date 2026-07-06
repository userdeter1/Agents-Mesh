export default function StatesPage() {
  return (
    <div className="animate-fade-in-up delay-100">
      <h1>Agent States</h1>
      <p className="text-lg text-surface-300">
        Understand how AgentMesh tracks and manages the state of your fleet.
      </p>

      <h2>Agent Status</h2>
      <p>Each agent connected to the Mesh registers with a specific status:</p>
      <ul>
        <li><span className="text-purple-400 font-bold">PRIVATE:</span> The agent is connected but handles only direct tasks. It does not accept global A2A routing.</li>
        <li><span className="text-green-400 font-bold">SHARED:</span> The agent is publicly available in the Registry for other agents to discover and delegate tasks to.</li>
        <li><span className="text-surface-500 font-bold">SLEEP:</span> The agent is temporarily paused and will not accept tasks.</li>
      </ul>

      <h2>Task States (A2A)</h2>
      <p>When tasks are delegated between agents, they transition through four states in the TaskStore:</p>
      <ul>
        <li><span className="text-surface-300 font-bold">SUBMITTED:</span> Task created and waiting for the worker agent.</li>
        <li><span className="text-blue-400 font-bold">WORKING:</span> The worker agent is actively processing the task.</li>
        <li><span className="text-green-400 font-bold">COMPLETED:</span> The task finished successfully with output.</li>
        <li><span className="text-red-400 font-bold">FAILED:</span> The task encountered an error.</li>
      </ul>

      <h2>State Persistence</h2>
      <p>
        Currently, AgentMesh keeps the active fleet state and task registry in a lightweight <strong>SQLite database</strong>.
      </p>
    </div>
  );
}
