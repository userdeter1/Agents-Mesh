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
  description?: string;
  status: "private" | "shared" | "sleep";
  connected_at: string;
  last_heartbeat_at: string;
  last_activity_at?: string;
  is_online: boolean;
}

export async function listAgents(): Promise<Agent[]> {
  const response = await fetch(`${SERVER_URL}/agents`);
  if (!response.ok)
    throw new Error(`Failed to fetch agents: ${response.status}`);
  return response.json();
}

// ---------------------------------------------------------------------------
// Chat streaming (SSE via POST — cannot use EventSource which is GET-only)
// ---------------------------------------------------------------------------

export interface AGUIEvent {
  type: string;
  [key: string]: unknown;
}

export async function streamChat(
  agentId: string,
  message: string,
  onEvent: (event: AGUIEvent) => void,
): Promise<void> {
  const response = await fetch(`${SERVER_URL}/agents/${agentId}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      threadId: crypto.randomUUID(),
      runId: crypto.randomUUID(),
      messages: [
        { id: crypto.randomUUID(), role: "user", content: message },
      ],
    }),
  });

  if (!response.ok) {
    throw new Error(`Chat request failed: ${response.status}`);
  }

  const reader = response.body!.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;

    buffer += decoder.decode(value, { stream: true });

    // SSE frames are delimited by double-newlines. Because TCP chunks can
    // split at arbitrary byte offsets, we accumulate into a buffer and only
    // process complete frames (those followed by \n\n).
    const parts = buffer.split("\n\n");
    buffer = parts.pop() || "";

    for (const part of parts) {
      const trimmed = part.trim();
      if (trimmed.startsWith("data: ")) {
        try {
          onEvent(JSON.parse(trimmed.slice(6)));
        } catch {
          // Malformed JSON — skip silently
        }
      }
    }
  }
}
