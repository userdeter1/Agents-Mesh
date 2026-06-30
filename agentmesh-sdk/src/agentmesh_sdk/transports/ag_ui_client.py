import uuid
from typing import List, Dict, Any, Optional

class AgUIFormatter:
    """
    Formatte les réponses d'un agent (texte, appels d'outils) en événements AG-UI
    pour être transmis au serveur.
    """

    @staticmethod
    def format_response(
        text: str,
        tools_used: Optional[List[Dict[str, Any]]] = None,
        chunk_size: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Transforme une réponse textuelle (et d'éventuels appels d'outils)
        en une séquence d'événements AG-UI.
        
        Args:
            text: Le texte généré par l'agent.
            tools_used: Une liste d'outils utilisés par l'agent. Chaque outil doit être un dictionnaire 
                        avec 'toolCallName' et 'content' (ou 'name' et 'result').
            chunk_size: Nombre de caractères par chunk pour simuler le streaming.
            
        Returns:
            Une liste d'événements AG-UI (dictionnaires).
        """
        events = []
        message_id = str(uuid.uuid4())
        
        # 1. TEXT_MESSAGE_START
        events.append({
            "type": "TEXT_MESSAGE_START",
            "messageId": message_id,
            "role": "assistant"
        })
        
        # 2. TEXT_MESSAGE_CONTENT (Découpage en chunks pour simuler le streaming MVP)
        if text:
            # S'assurer d'émettre au moins un chunk si le texte n'est pas vide
            for i in range(0, len(text), chunk_size):
                chunk = text[i:i+chunk_size]
                events.append({
                    "type": "TEXT_MESSAGE_CONTENT",
                    "messageId": message_id,
                    "delta": chunk
                })
        else:
            # Même si le texte est vide, on peut émettre un chunk vide pour respecter la spécification (≥1 content)
            # ou on décide de ne rien émettre. L'issue dit "TEXT_MESSAGE_CONTENT (≥1)", ajoutons-en un vide si texte vide
            events.append({
                "type": "TEXT_MESSAGE_CONTENT",
                "messageId": message_id,
                "delta": ""
            })
                
        # 3. TEXT_MESSAGE_END
        events.append({
            "type": "TEXT_MESSAGE_END",
            "messageId": message_id
        })
        
        # 4. Appels d'outils (si présents)
        # On les place après le texte pour ce MVP, ou ils pourraient être avant selon l'API de l'agent.
        if tools_used:
            for tool in tools_used:
                tool_call_id = tool.get("toolCallId", str(uuid.uuid4()))
                tool_name = tool.get("toolCallName", tool.get("name", "unknown_tool"))
                tool_content = tool.get("content", tool.get("result", ""))
                
                events.append({
                    "type": "TOOL_CALL_START",
                    "toolCallId": tool_call_id,
                    "toolCallName": tool_name,
                    "parentMessageId": message_id
                })
                
                events.append({
                    "type": "TOOL_CALL_RESULT",
                    "messageId": str(uuid.uuid4()),
                    "toolCallId": tool_call_id,
                    "content": str(tool_content),
                    "role": "tool"
                })
                
        return events
