import asyncio
import logging
import json
from datetime import datetime, timezone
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

                    # Gestion du passage en mode sleep (inactivité de + de 60 secondes)
                    # Note: Les agents effectuant une longue tâche A2A (> 60s) sans
                    # envoyer de message intermédiaire passeront temporairement en mode "sleep".
                    # Cette limite est acceptée pour le MVP car les tâches A2A sont généralement courtes.
                    if is_online and agent.status == "private" and agent.last_activity_at:
                        now = datetime.now(timezone.utc)
                        activity_time = agent.last_activity_at
                        if activity_time.tzinfo is None:
                            activity_time = activity_time.replace(tzinfo=timezone.utc)
                        if (now - activity_time).total_seconds() > 60:
                            registry.update_status(agent.id, "sleep")
                            logger.info(f"Agent {agent.id} went to sleep due to inactivity")

        except asyncio.CancelledError:
            break
        except Exception as e:
            logger.error(f"Error in heartbeat_checker_task: {e}")
