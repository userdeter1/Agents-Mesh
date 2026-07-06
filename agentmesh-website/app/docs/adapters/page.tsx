export default function AdaptersPage() {
  return (
    <div className="animate-fade-in-up delay-100">
      <h1>Framework Adapters</h1>
      <p className="text-lg text-surface-300">
        AgentMesh natively integrates with major market frameworks through an extensible adapter system.
      </p>

      <h2>Supported Frameworks</h2>
      <p>To enable a framework, install the corresponding extension (<code>extra</code>):</p>
      
      <table>
        <thead>
          <tr>
            <th>Framework</th>
            <th>Installation Command</th>
            <th>Notes</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><strong>Agno</strong></td>
            <td><code>uv sync --extra agno</code></td>
            <td>Full support, including real-time tool calls.</td>
          </tr>
          <tr>
            <td><strong>LangChain</strong></td>
            <td><code>uv sync --extra langchain</code></td>
            <td>Full support via legacy AgentExecutor.</td>
          </tr>
          <tr>
            <td><strong>LangGraph</strong></td>
            <td><code>uv sync --extra langgraph</code></td>
            <td>Full support for modern create_react_agent.</td>
          </tr>
          <tr>
            <td><strong>CrewAI</strong></td>
            <td><code>uv sync --extra crewai</code></td>
            <td><em>Note: Real-time tool calls forwarding is not yet supported.</em></td>
          </tr>
          <tr>
            <td><strong>AutoGen</strong></td>
            <td><code>uv sync --extra autogen</code></td>
            <td>Full support.</td>
          </tr>
        </tbody>
      </table>

      <h2>Integration Example</h2>
      <p>Here is how to integrate an Agno agent:</p>
      
      <pre><code>{`import asyncio
from agentmesh_sdk import MeshNode
from agentmesh_sdk.adapters.agno_adapter import AgnoAdapter
from agno.agent import Agent

async def main():
    # 1. Define your business agent
    my_agent = Agent(name="Assistant", description="A smart agent")

    # 2. Wrap it in the adapter
    adapter = AgnoAdapter(my_agent)

    # 3. Connect to the AgentMesh network
    node = MeshNode(
        agent_id="my-agent-1",
        name="Assistant",
        agent=my_agent,
        adapter=adapter,
    )
    await node.connect()

if __name__ == "__main__":
    asyncio.run(main())`}</code></pre>

      <blockquote className="mt-8">
        <p><strong>Note:</strong> You can create your own custom adapters by implementing the <code>AgentAdapter</code> interface from <code>agentmesh_sdk.adapters.base</code>.</p>
      </blockquote>
    </div>
  );
}
