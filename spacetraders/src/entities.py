from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from st.src.agent import Agent

class BaseEntity:
    """All entities inherit base magic methods from this class"""

    def __getattr__(self, name: str):
        if name == 'data':
            return {}
        elif res:=self.data.get(name):
            return res
        else:
            raise AttributeError(f"'{self.__class__.__name__}' object has no attribute '{name}'")

    def __str__(self):
        if self.symbol:
            return str(self.symbol)
        else:
            return str(self.data)

    def __repr__(self):
        return self.__str__()


class BaseEntityNonAgent(BaseEntity):

    def __init__(self, agent: Agent, data: dict = {}) -> None:
        self.agent = agent
        self.data = data
        self.get = agent.get
        self.post = agent.post

    @property
    def loc(self):
        """TODO
        """

        try:
            return self.x, self.y
        except Exception:
            raise ValueError(f"'{self.__class__.__name__}' object has no location")


