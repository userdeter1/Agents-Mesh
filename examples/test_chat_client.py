import asyncio
import json
import httpx

async def main():
    print("Envoi de la requête au serveur (agent-id: chat-agent-1)...")
    async with httpx.AsyncClient() as client:
        try:
            async with client.stream(
                "POST",
                "http://localhost:8000/agents/chat-agent-1/chat",
                json={
                    "threadId": "thread-1",
                    "runId": "run-1",
                    "messages": [{"id": "m1", "role": "user", "content": "Quelle heure est-il ?"}],
                },
                timeout=35.0,
            ) as response:
                if response.status_code != 200:
                    print(f"Erreur de connexion : HTTP {response.status_code}")
                    return

                async for line in response.aiter_lines():
                    if line.startswith("data: "):
                        event = json.loads(line.removeprefix("data: "))
                        if event["type"] == "TEXT_MESSAGE_CONTENT":
                            print(event["delta"], end="", flush=True)
                        elif event["type"] == "TOOL_CALL_START":
                            print(f"\n[Outil appelé: {event['toolCallName']}]", flush=True)
                        elif event["type"] == "RUN_FINISHED":
                            print("\n[Terminé]")
                        elif event["type"] == "RUN_ERROR":
                            print(f"\n[Erreur: {event['message']}]")
        except Exception as e:
            print(f"Erreur lors de la requête : {e}")

if __name__ == "__main__":
    asyncio.run(main())
