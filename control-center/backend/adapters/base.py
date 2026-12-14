# Reviewed excerpt from the deployed Agent Control Center.
# Code is unchanged. Angle-bracket values replace real host addresses,
# private paths and Home Assistant entity identifiers, and must be supplied
# per installation. An excerpt for review, not a deployable service.
from typing import Protocol, AsyncIterator
from backend.schemas import Agent, RuntimeEvent, TaskCreate


class Unavailable(RuntimeError):
    pass


class AgentAdapter(Protocol):
    async def discover(self) -> list[Agent]: ...
    async def status(self, agent_id: str) -> RuntimeEvent: ...
    async def submit(self, task_id: str, task: TaskCreate) -> str: ...
    def events(self) -> AsyncIterator[RuntimeEvent]: ...
    async def result(self, task_id: str) -> dict: ...


class DisconnectedAdapter:
    name = 'external'

    async def discover(self):
        raise Unavailable(f'{self.name}: runtime not connected')

    async def status(self, agent_id):
        raise Unavailable(f'{self.name}: runtime not connected')

    async def submit(self, task_id, task):
        raise Unavailable(f'{self.name}: no authenticated runtime connection')

    async def events(self):
        raise Unavailable(f'{self.name}: event stream not connected')
        yield  # Defines the async iterator contract.

    async def result(self, task_id):
        raise Unavailable(f'{self.name}: results not connected')


class MockAdapter(DisconnectedAdapter):
    name = 'mock'

    async def submit(self, task_id, task):
        return f'demo:{task_id}'
