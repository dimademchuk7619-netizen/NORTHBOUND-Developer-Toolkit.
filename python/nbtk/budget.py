"""API spending budget guard."""
from dataclasses import dataclass


@dataclass
class Budget:
    limit_usd: float
    spent_usd: float=0.0
    def add(self,cost:float)->float:
        if cost<0: raise ValueError("Cost cannot be negative")
        if self.spent_usd+cost>self.limit_usd:
            raise ValueError("API budget exceeded")
        self.spent_usd+=cost
        return self.spent_usd
