from __future__ import annotations

import dataclasses
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from dreaditor.constants import Scenario


@dataclasses.dataclass(frozen=True)
class ActorRef:
    scenario: Scenario
    layer: str
    sublayer: str
    name: str

    def __repr__(self) -> str:
        return f"{self.scenario.name}/{self.layer}/{self.sublayer}/{self.name}"
