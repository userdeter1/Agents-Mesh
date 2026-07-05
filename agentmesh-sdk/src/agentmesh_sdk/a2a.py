import asyncio
import httpx

async def delegate_task(
    server_url: str,
    from_agent_id: str,
    to_agent_id: str,
    input_text: str,
    poll_interval: float = 1.0,
    timeout: float = 30.0,
) -> str:
    """
    Délègue une tâche à un autre agent connecté au même serveur AgentMesh,
    et attend le résultat par polling.

    Conçue pour être appelée directement depuis un outil Agno.

    Raises:
        TimeoutError: si la tâche ne se termine pas dans le délai imparti.
        RuntimeError: si la tâche échoue côté agent cible (task_error).
    """
    # Force clean server_url (no trailing slash)
    server_url = server_url.rstrip("/")
    
    async with httpx.AsyncClient() as client:
        # 1. Soumission de la tâche
        response = await client.post(
            f"{server_url}/agents/{to_agent_id}/tasks",
            json={"fromAgentId": from_agent_id, "input": input_text},
        )
        response.raise_for_status()
        
        data = response.json()
        task_id = data["taskId"]

        # 2. Polling du statut
        elapsed = 0.0
        while elapsed < timeout:
            status_response = await client.get(
                f"{server_url}/agents/{to_agent_id}/tasks/{task_id}"
            )
            status_response.raise_for_status()
            task_data = status_response.json()

            if task_data["status"] == "completed":
                return task_data["output"]
            if task_data["status"] == "failed":
                error_msg = task_data.get("error", "Unknown error")
                raise RuntimeError(f"Task failed: {error_msg}")

            # 'submitted' or 'working' -> continue polling
            await asyncio.sleep(poll_interval)
            elapsed += poll_interval

        raise TimeoutError(f"Task {task_id} did not complete within {timeout}s")
