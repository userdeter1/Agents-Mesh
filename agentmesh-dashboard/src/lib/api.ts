const SERVER_URL =
  process.env.NEXT_PUBLIC_AGENTMESH_SERVER_URL || "http://localhost:8000";

export async function checkHealth(): Promise<boolean> {
  try {
    const response = await fetch(`${SERVER_URL}/health`);
    return response.ok;
  } catch {
    return false;
  }
}

export interface Agent {
  id: string;
  name: string;
  status: "private" | "shared" | "sleep";
  connected_at: string;
  last_heartbeat_at: string;
  is_online: boolean;
}

export async function listAgents(): Promise<Agent[]> {
  const response = await fetch(`${SERVER_URL}/agents`);
  if (!response.ok)
    throw new Error(`Failed to fetch agents: ${response.status}`);
  return response.json();
}
