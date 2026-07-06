export default function Home() {
  return (
    <div className="flex flex-col items-center">
      {/* Hero Section */}
      <section className="relative w-full overflow-hidden pb-20 pt-32 sm:pt-40 lg:pt-48">
        <div className="absolute inset-0 -z-10 bg-[radial-gradient(ellipse_at_top,_var(--tw-gradient-stops))] from-brand-900/40 via-surface-950 to-surface-950"></div>
        
        {/* Animated background blobs */}
        <div className="absolute left-1/2 top-0 -z-10 -translate-x-1/2 translate-y-[-10%] opacity-20 blur-[120px] animate-pulse-glow">
          <div className="h-[400px] w-[800px] rounded-full bg-gradient-to-r from-brand-500 to-accent-500"></div>
        </div>

        <div className="container mx-auto px-4 text-center">
          <div className="animate-fade-in-up">
            <span className="inline-flex items-center rounded-full border border-brand-500/30 bg-brand-500/10 px-3 py-1 text-sm font-medium text-brand-300 backdrop-blur-sm">
              <span className="mr-2 flex h-2 w-2 rounded-full bg-brand-400 animate-pulse"></span>
              AgentMesh v0.1.0 is live
            </span>
          </div>

          <h1 className="animate-fade-in-up delay-100 mx-auto mt-8 max-w-4xl text-5xl font-extrabold tracking-tight text-surface-50 sm:text-7xl">
            The Self-Hosted <br />
            <span className="text-brand-400">
              AI Agent Fleet Manager
            </span>
          </h1>
          
          <p className="animate-fade-in-up delay-200 mx-auto mt-6 max-w-2xl text-lg text-surface-300 sm:text-xl">
            A powerful, framework-agnostic hub to orchestrate, monitor, and interact with multiple AI agents in real-time. Keep full control over your data.
          </p>
          
          <div className="animate-fade-in-up delay-300 mt-10 flex flex-col items-center justify-center gap-4 sm:flex-row">
            <a
              href="/docs"
              className="rounded-full bg-brand-600 px-8 py-3.5 text-sm font-semibold text-white shadow-lg shadow-brand-500/30 transition-all hover:bg-brand-500 hover:shadow-brand-500/50"
            >
              Get Started
            </a>
            <a
              href="#features"
              className="glass rounded-full px-8 py-3.5 text-sm font-semibold text-surface-200 transition-colors hover:bg-surface-800 hover:text-surface-50"
            >
              Explore Features
            </a>
          </div>

          {/* Code snippet */}
          <div className="animate-fade-in-up delay-400 mx-auto mt-16 max-w-3xl">
            <div className="glass overflow-hidden rounded-2xl border border-surface-700/50 shadow-2xl">
              <div className="flex items-center gap-2 border-b border-surface-700/50 bg-surface-900/50 px-4 py-3">
                <div className="flex gap-1.5">
                  <div className="h-3 w-3 rounded-full bg-red-500/80"></div>
                  <div className="h-3 w-3 rounded-full bg-yellow-500/80"></div>
                  <div className="h-3 w-3 rounded-full bg-green-500/80"></div>
                </div>
                <div className="ml-4 text-xs text-surface-400 font-mono">quickstart.sh</div>
              </div>
              <div className="p-6 text-left text-sm font-mono text-surface-300">
                <div className="flex"><span className="mr-4 select-none text-surface-600">1</span><span className="text-accent-400"># Install dependencies</span></div>
                <div className="flex"><span className="mr-4 select-none text-surface-600">2</span><span className="text-surface-100">uv sync</span></div>
                <div className="flex"><span className="mr-4 select-none text-surface-600">3</span><span></span></div>
                <div className="flex"><span className="mr-4 select-none text-surface-600">4</span><span className="text-accent-400"># Start the real-time server</span></div>
                <div className="flex"><span className="mr-4 select-none text-surface-600">5</span><span className="text-surface-100">uv run uvicorn agentmesh_server.main:app --reload</span></div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* How it Works Section */}
      <section className="w-full py-24 bg-surface-900/50">
        <div className="container mx-auto px-4 text-center">
          <h2 className="text-3xl font-bold tracking-tight text-surface-50 sm:text-4xl mb-12">How it works in 3 simple steps</h2>
          
          <div className="grid gap-8 md:grid-cols-3 max-w-5xl mx-auto">
            <div className="glass p-8 rounded-2xl relative">
              <div className="absolute -top-5 left-1/2 -translate-x-1/2 h-10 w-10 rounded-full bg-brand-500 text-white font-bold flex items-center justify-center border-4 border-surface-950">1</div>
              <h3 className="mt-4 text-xl font-bold text-surface-100 mb-2">Wrap</h3>
              <p className="text-surface-400 text-sm">Use our simple adapter to wrap your existing Agno or LangChain agents.</p>
            </div>
            
            <div className="glass p-8 rounded-2xl relative">
              <div className="absolute -top-5 left-1/2 -translate-x-1/2 h-10 w-10 rounded-full bg-brand-500 text-white font-bold flex items-center justify-center border-4 border-surface-950">2</div>
              <h3 className="mt-4 text-xl font-bold text-surface-100 mb-2">Connect</h3>
              <p className="text-surface-400 text-sm">Your agents automatically dial into the AgentMesh WebSocket server.</p>
            </div>
            
            <div className="glass p-8 rounded-2xl relative">
              <div className="absolute -top-5 left-1/2 -translate-x-1/2 h-10 w-10 rounded-full bg-brand-500 text-white font-bold flex items-center justify-center border-4 border-surface-950">3</div>
              <h3 className="mt-4 text-xl font-bold text-surface-100 mb-2">Observe</h3>
              <p className="text-surface-400 text-sm">Open the Dashboard and start interacting with your entire fleet instantly.</p>
            </div>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section id="features" className="w-full py-24 bg-surface-950 relative">
        <div className="container mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-3xl font-bold tracking-tight text-surface-50 sm:text-4xl">Everything you need to orchestrate agents</h2>
            <p className="mt-4 text-surface-300">AgentMesh abstracts the complexity of managing multiple AI agents.</p>
          </div>

          <div className="grid gap-8 md:grid-cols-2 lg:grid-cols-3">
            {/* Feature 1 */}
            <div className="glass glass-hover group rounded-2xl p-8 transition-all">
              <div className="mb-4 inline-flex h-12 w-12 items-center justify-center rounded-xl bg-brand-500/10 text-brand-400 group-hover:scale-110 transition-transform">
                <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="m12 3-1.912 5.813a2 2 0 0 1-1.275 1.275L3 12l5.813 1.912a2 2 0 0 1 1.275 1.275L12 21l1.912-5.813a2 2 0 0 1 1.275-1.275L21 12l-5.813-1.912a2 2 0 0 1-1.275-1.275L12 3Z"/></svg>
              </div>
              <h3 className="mb-3 text-xl font-bold text-surface-100">Framework Agnostic</h3>
              <p className="text-surface-400">Compatible with major frameworks: Agno, LangChain, LangGraph, CrewAI, and AutoGen via an elegant adapter system.</p>
            </div>

            {/* Feature 2 */}
            <div className="glass glass-hover group rounded-2xl p-8 transition-all">
              <div className="mb-4 inline-flex h-12 w-12 items-center justify-center rounded-xl bg-accent-500/10 text-accent-400 group-hover:scale-110 transition-transform">
                <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><circle cx="12" cy="12" r="10"/><path d="M12 2a14.5 14.5 0 0 0 0 20 14.5 14.5 0 0 0 0-20"/><path d="M2 12h20"/></svg>
              </div>
              <h3 className="mb-3 text-xl font-bold text-surface-100">Real-Time WebSockets</h3>
              <p className="text-surface-400">Low-latency bidirectional communication. Response streaming and tool calls dispatch instantly to the UI.</p>
            </div>

            {/* Feature 3 */}
            <div className="glass glass-hover group rounded-2xl p-8 transition-all">
              <div className="mb-4 inline-flex h-12 w-12 items-center justify-center rounded-xl bg-blue-500/10 text-blue-400 group-hover:scale-110 transition-transform">
                <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>
              </div>
              <h3 className="mb-3 text-xl font-bold text-surface-100">Agent-to-Agent (A2A)</h3>
              <p className="text-surface-400">Built-in discovery registry and task delegation. Let your agents collaborate securely within the Mesh.</p>
            </div>

            {/* Feature 4 */}
            <div className="glass glass-hover group rounded-2xl p-8 transition-all">
              <div className="mb-4 inline-flex h-12 w-12 items-center justify-center rounded-xl bg-purple-500/10 text-purple-400 group-hover:scale-110 transition-transform">
                <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><rect width="18" height="18" x="3" y="3" rx="2"/><path d="M3 9h18"/><path d="M9 21V9"/></svg>
              </div>
              <h3 className="mb-3 text-xl font-bold text-surface-100">AGUI (Agentic GUI)</h3>
              <p className="text-surface-400">Go beyond text chats. Agents can generate and stream rich interactive UI components directly to the user interface in real-time.</p>
            </div>

            {/* Feature 5 */}
            <div className="glass glass-hover group rounded-2xl p-8 transition-all md:col-span-2 lg:col-span-2">
              <div className="mb-4 inline-flex h-12 w-12 items-center justify-center rounded-xl bg-orange-500/10 text-orange-400 group-hover:scale-110 transition-transform">
                <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>
              </div>
              <h3 className="mb-3 text-xl font-bold text-surface-100">Self-Hosted & Private</h3>
              <p className="text-surface-400">Run the server and the UI entirely on your infrastructure. Keep complete control over your agents' code, data, and logs without exposing them to third-party platforms. Docker-ready for easy deployment.</p>
            </div>
          </div>
        </div>
      </section>

      {/* Code integration Section */}
      <section id="frameworks" className="w-full py-24 bg-surface-900 border-t border-surface-800">
        <div className="container mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex flex-col lg:flex-row items-center gap-16">
            <div className="lg:w-1/2">
              <h2 className="text-3xl font-bold text-surface-50">Drop-in integration</h2>
              <p className="mt-4 text-surface-300 text-lg">Wrap your existing agents with AgentMesh adapters in just a few lines of code. No need to rewrite your agent logic.</p>
              
              <ul className="mt-8 space-y-4">
                <li className="flex items-center gap-3 text-surface-200">
                  <div className="h-2 w-2 rounded-full bg-brand-500"></div> Agno
                </li>
                <li className="flex items-center gap-3 text-surface-200">
                  <div className="h-2 w-2 rounded-full bg-brand-500"></div> LangChain & LangGraph
                </li>
                <li className="flex items-center gap-3 text-surface-200">
                  <div className="h-2 w-2 rounded-full bg-brand-500"></div> CrewAI
                </li>
                <li className="flex items-center gap-3 text-surface-200">
                  <div className="h-2 w-2 rounded-full bg-brand-500"></div> AutoGen
                </li>
              </ul>
              
              <div className="mt-8">
                <a href="/docs/adapters" className="text-brand-400 hover:text-brand-300 font-medium inline-flex items-center gap-1">
                  Read the docs
                  <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M5 12h14"/><path d="m12 5 7 7-7 7"/></svg>
                </a>
              </div>
            </div>
            
            <div className="lg:w-1/2 w-full">
              <div className="glass rounded-xl overflow-hidden shadow-2xl">
                <div className="bg-surface-800/80 px-4 py-2 border-b border-surface-700/50 flex gap-4">
                  <span className="text-sm font-medium text-brand-300 border-b-2 border-brand-400 pb-2">Agno Example</span>
                </div>
                <div className="p-6 overflow-x-auto">
<pre className="!bg-transparent !p-0 !border-0 text-sm font-mono text-surface-300">
<code><span className="text-pink-400">import</span> asyncio
<span className="text-pink-400">from</span> agentmesh_sdk <span className="text-pink-400">import</span> MeshNode
<span className="text-pink-400">from</span> agentmesh_sdk.adapters.agno_adapter <span className="text-pink-400">import</span> AgnoAdapter
<span className="text-pink-400">from</span> agno.agent <span className="text-pink-400">import</span> Agent

<span className="text-surface-500"># 1. Define your agent</span>
my_agent = <span className="text-yellow-200">Agent</span>(name=<span className="text-green-300">"Assistant"</span>)

<span className="text-surface-500"># 2. Wrap it</span>
adapter = <span className="text-yellow-200">AgnoAdapter</span>(my_agent)

<span className="text-surface-500"># 3. Connect to the Mesh</span>
node = <span className="text-yellow-200">MeshNode</span>(
    agent_id=<span className="text-green-300">"my-agent-1"</span>,
    name=<span className="text-green-300">"Assistant"</span>,
    agent=my_agent,
    adapter=adapter,
)

<span className="text-pink-400">await</span> node.<span className="text-blue-300">connect</span>()</code>
</pre>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Use Cases Section */}
      <section className="w-full py-24 bg-surface-950 relative border-t border-surface-800">
        <div className="container mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-3xl font-bold tracking-tight text-surface-50 sm:text-4xl">Built for complex agentic workflows</h2>
            <p className="mt-4 text-surface-300">Discover what you can build when agents communicate effortlessly.</p>
          </div>

          <div className="grid gap-8 md:grid-cols-3">
            <div className="glass p-8 rounded-2xl border border-surface-700/50">
              <h3 className="text-xl font-bold text-brand-300 mb-3">Customer Support Swarms</h3>
              <p className="text-surface-400">Deploy a front-line routing agent that passes complex queries to specialized technical agents, all while streaming real-time status updates back to the user via WebSocket.</p>
            </div>
            <div className="glass p-8 rounded-2xl border border-surface-700/50">
              <h3 className="text-xl font-bold text-accent-300 mb-3">Autonomous Research</h3>
              <p className="text-surface-400">Launch a central orchestrator that spawns worker agents to scrape, summarize, and fact-check. Monitor the entire sub-agent task tree dynamically in the dashboard.</p>
            </div>
            <div className="glass p-8 rounded-2xl border border-surface-700/50">
              <h3 className="text-xl font-bold text-purple-300 mb-3">Multi-Agent Coding</h3>
              <p className="text-surface-400">Create a virtual software team: an Architect agent designs the plan, Coder agents implement it, and Reviewer agents validate the code. AgentMesh handles the peer-to-peer state sharing.</p>
            </div>
          </div>
        </div>
      </section>

      {/* Open Source Promise */}
      <section className="w-full py-24 bg-surface-900/30">
        <div className="container mx-auto px-4 text-center max-w-4xl">
          <div className="inline-flex h-16 w-16 items-center justify-center rounded-2xl bg-surface-800 text-surface-50 mb-6 border border-surface-700">
            <svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>
          </div>
          <h2 className="text-3xl font-bold text-surface-50 mb-6">Your data. Your infrastructure.</h2>
          <p className="text-xl text-surface-300 mb-8">
            Stop relying on black-box platforms that own your agent logs and prompt histories. AgentMesh is 100% open-source and designed to be self-hosted securely on your own servers or local machine.
          </p>
          <div className="flex justify-center gap-4">
            <div className="flex items-center text-sm text-surface-400"><svg className="w-4 h-4 mr-2 text-brand-400" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><polyline points="20 6 9 17 4 12"/></svg> MIT Licensed</div>
            <div className="flex items-center text-sm text-surface-400"><svg className="w-4 h-4 mr-2 text-brand-400" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><polyline points="20 6 9 17 4 12"/></svg> No Telemetry</div>
            <div className="flex items-center text-sm text-surface-400"><svg className="w-4 h-4 mr-2 text-brand-400" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><polyline points="20 6 9 17 4 12"/></svg> SQLite/Postgres Ready</div>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="relative w-full overflow-hidden py-32 bg-brand-950/20">
        <div className="absolute inset-0 -z-10 bg-[radial-gradient(ellipse_at_center,_var(--tw-gradient-stops))] from-brand-900/30 via-surface-950 to-surface-950"></div>
        <div className="container mx-auto px-4 text-center">
          <h2 className="text-4xl font-extrabold text-white mb-6">Ready to mesh your agents?</h2>
          <p className="text-xl text-brand-200/80 mb-10 max-w-2xl mx-auto">Get the server running locally in under 5 minutes and connect your first agent today.</p>
          <a
            href="/docs/quickstart"
            className="inline-flex items-center justify-center rounded-full bg-brand-500 px-8 py-4 text-lg font-bold text-white shadow-lg shadow-brand-500/30 transition-all hover:bg-brand-400 hover:scale-105"
          >
            Read the Quickstart
            <svg className="ml-2 h-5 w-5" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M5 12h14"/><path d="m12 5 7 7-7 7"/></svg>
          </a>
        </div>
      </section>
    </div>
  );
}
