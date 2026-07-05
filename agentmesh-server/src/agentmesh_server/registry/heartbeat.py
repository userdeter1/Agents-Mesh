import asyncio
import logging
import json
from agentmesh_server.db import session as db_session
from agentmesh_server.registry.service import AgentRegistry

logger = logging.getLogger("agentmesh.heartbeat")


async def heartbeat_checker_task():
    """
    Tâche de fond qui tourne toutes les 10 secondes.
    Elle ne modifie pas la base de données (is_online est calculé à la volée),
    mais elle loggue les agents qui viennent de passer hors ligne.
    """
    # On garde en mémoire les agents qu'on sait hors ligne pour ne pas spammer les logs
    offline_agents_cache = set()

    while True:
        try:
            await asyncio.sleep(10)

            # Utilise une session courte juste pour la vérification
            with db_session.SessionLocal() as db:
                registry = AgentRegistry(db)
                agents = registry.list_agents()

                for agent in agents:
                    is_online = agent.is_online
                    was_offline = agent.id in offline_agents_cache

                    if not is_online and not was_offline:
                        # L'agent vient de passer hors ligne
                        offline_agents_cache.add(agent.id)
                        last_hb = (
                            agent.last_heartbeat_at.isoformat()
                            if agent.last_heartbeat_at
                            else "unknown"
                        )
                        log_msg = {
                            "event": "agent_offline",
                            "agent_id": agent.id,
                            "last_heartbeat_at": last_hb,
                        }
                        logger.info(json.dumps(log_msg))
                    elif is_online and was_offline:
                        # L'agent est revenu en ligne (optionnel de logger, mais on nettoie le cache)
                        offline_agents_cache.remove(agent.id)

        except asyncio.CancelledError:
            break
        except Exception as e:
            logger.error(f"Error in heartbeat_checker_task: {e}")
