from __future__ import annotations

from dataclasses import dataclass, field
from uuid import uuid4

from opencode_agent.events import EventBus
from opencode_agent.hooks.engine import HooksEngine
from opencode_agent.llm import GenerateRequest, LLMProvider, Message
from opencode_agent.tools.base import ToolContext
from opencode_agent.tools.registry import ToolRegistry


@dataclass
class ExecutionResult:
    session_id: str
    messages: list[Message] = field(default_factory=list)
    observations: list[str] = field(default_factory=list)


class ExecutorAgent:
    def __init__(
        self,
        provider: LLMProvider,
        tools: ToolRegistry,
        event_bus: EventBus | None = None,
        hooks: HooksEngine | None = None,
        max_iterations: int = 8,
    ) -> None:
        self.provider = provider
        self.tools = tools
        self.event_bus = event_bus or EventBus()
        self.hooks = hooks or HooksEngine()
        self.max_iterations = max_iterations

    async def run(self, task: str, context: ToolContext) -> ExecutionResult:
        result = ExecutionResult(session_id=context.session_id or str(uuid4()))
        messages = [
            Message(role="system", content="You are OpenCodeAgent. Think, act with tools, observe, reflect."),
            Message(role="user", content=task),
        ]
        for _ in range(self.max_iterations):
            response = await self.provider.generate(
                GenerateRequest(messages=messages, tools=self.tools.specs())
            )
            messages.append(response.message)
            result.messages.append(response.message)
            if not response.message.tool_calls:
                break
            for call in response.message.tool_calls:
                tool = self.tools.get(call.name)
                await self.hooks.run("before_tool_call", {"tool": call.name, "arguments": call.arguments})
                await self.event_bus.publish("tool_called", {"tool": call.name, "arguments": call.arguments})
                observation = await tool.execute(call.arguments, context)
                await self.hooks.run("after_tool_call", {"tool": call.name, "result": observation.model_dump()})
                content = observation.model_dump_json()
                result.observations.append(content)
                messages.append(Message(role="tool", content=content, tool_call_id=call.id))
        return result

