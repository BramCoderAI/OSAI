from __future__ import annotations

from abc import ABC, abstractmethod

from shared.models.agent_models import AgentActionResult


class CapabilityHandler(ABC):
    @abstractmethod
    def execute(self, action_name: str, parameters: dict, lang: str) -> AgentActionResult:
        raise NotImplementedError