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
