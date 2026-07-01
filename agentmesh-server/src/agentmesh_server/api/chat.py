import asyncio
from typing import AsyncGenerator
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import StreamingResponse

from agentmesh_server.transports.ag_ui import AGUITransport, RunAgentInput

router = APIRouter()

@router.post("/agents/{agent_id}/chat")
async def chat_with_agent(agent_id: str, run_input: RunAgentInput, request: Request):
    """
    Ouvre un flux SSE relayant les événements AG-UI de l'exécution de l'agent
    ciblé. Envoie d'abord le message utilisateur à l'agent via la connexion
    WebSocket active, puis stream les événements émis par AGUITransport.

    404 immédiat (avant ouverture du flux) si l'agent n'a pas de connexion
    WebSocket active.
    """
    # Récupération du mécanisme d'accès partagé mis en place depuis api/agents.py
    transports = getattr(request.app.state, "transports", {})
    if agent_id not in transports:
        raise HTTPException(
            status_code=404,
            detail=f"Agent '{agent_id}' n'est pas connecté",
        )
    
    ws_transport = transports[agent_id]
    
    if not ws_transport.acquire_run(agent_id):
        raise HTTPException(
            status_code=409,
            detail=f"Une conversation est déjà en cours avec cet agent '{agent_id}'."
        )

    user_msgs = [m for m in run_input.messages if m.role == "user"]
    
    async def _execute_run(a_id: str, r_input: RunAgentInput) -> AsyncGenerator[dict, None]:
        """
        Lit les messages de l'agent depuis sa queue de réponses et les yield
        comme événements AG-UI bruts (dict) pour AGUITransport.handle_run.
        """
        queue = ws_transport.get_response_queue(a_id)
        while True:
            try:
                # Timeout de 30s : si l'agent ne répond pas du tout (ou met trop de temps),
                # on arrête d'attendre pour éviter de bloquer indéfiniment la route.
                message = await asyncio.wait_for(queue.get(), timeout=30.0)
            except asyncio.TimeoutError:
                raise RuntimeError("L'agent n'a pas répondu dans le délai imparti (30s).")
                
            if message is None or message.get("type") == "chat_finished":
                # Sentinel : l'agent a raccroché ou a signalé la fin, fin du stream
                break
            yield message

    agui_transport = AGUITransport(execute_run=_execute_run)

    async def sse_generator():
        try:
            # ENVOI DU MESSAGE AU TOUT DEBUT DU FLUX
            # Cet appel a lieu *après* l'ouverture de la connexion SSE, mais *avant* de
            # déléguer à handle_run. 
            # Cela réduit le risque de race condition car dès que l'agent reçoit le
            # message, notre générateur est prêt à lire les réponses.
            if user_msgs:
                content = " ".join([m.content for m in user_msgs])
                await ws_transport.send_message(agent_id, content)
                
            # Délégation de l'orchestration des événements AG-UI
            async for chunk in agui_transport.handle_run(agent_id, run_input):
                yield chunk
        except Exception as e:
            # En cas de crash inattendu (ex: WebSocket coupée brutalement), 
            # on tente d'envoyer un RUN_ERROR pour fermer proprement le flux SSE.
            import json
            yield f"data: {json.dumps({'type': 'RUN_ERROR', 'threadId': run_input.threadId, 'runId': run_input.runId, 'message': str(e)})}\n\n"
        finally:
            ws_transport.release_run(agent_id)

    return StreamingResponse(
        sse_generator(),
        media_type="text/event-stream"
    )
