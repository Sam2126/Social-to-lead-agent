"""
memory.py — Conversation state manager for the AutoStream agent.

Maintains full conversation history and lead-collection state across
multiple turns. This is the single source of truth for agent state.
"""

from dataclasses import dataclass, field
from typing import Optional, List, Dict
from enum import Enum


class LeadStage(Enum):
    """Tracks where we are in the lead-collection funnel."""
    NONE            = "none"
    ASKING_NAME     = "asking_name"
    ASKING_EMAIL    = "asking_email"
    ASKING_PLATFORM = "asking_platform"
    COMPLETE        = "complete"


@dataclass
class AgentMemory:
    """
    Holds all conversation state across multiple turns.

    Attributes:
        history    : Full message history for multi-turn context
        lead_stage : Current stage in the lead-collection flow
        name       : Captured user name
        email      : Captured user email
        platform   : Captured creator platform
        high_intent: True once user signals they want to sign up
    """
    history: List[Dict[str, str]] = field(default_factory=list)
    lead_stage: LeadStage = LeadStage.NONE
    name: Optional[str] = None
    email: Optional[str] = None
    platform: Optional[str] = None
    high_intent: bool = False

    def add_user_message(self, content: str):
        self.history.append({"role": "user", "content": content})

    def add_assistant_message(self, content: str):
        self.history.append({"role": "assistant", "content": content})

    def is_lead_complete(self) -> bool:
        return all([self.name, self.email, self.platform])

    def get_history_for_api(self) -> List[Dict[str, str]]:
        return self.history