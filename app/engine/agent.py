import re
from app.engine.providers.base import BaseProvider
from app.engine.prompts import REACT_SYSTEM_PROMPT


class AgentExecutor:
    MAX_STEPS = 10

    def __init__(self, provider: BaseProvider, tools: list, on_step=None):
        self.provider = provider
        self.tools = {t.name: t for t in tools}
        self.on_step = on_step  # Callback for real-time streaming

    def run(self, task: str) -> dict:
        tool_desc = "\n".join(
            f"- {t.name}: {t.description}" for t in self.tools.values()
        )
        system = REACT_SYSTEM_PROMPT.format(tool_descriptions=tool_desc)

        messages = [
            {"role": "system", "content": system},
            {"role": "user", "content": task},
        ]

        steps = []
        for step_num in range(self.MAX_STEPS):
            response = self.provider.chat(messages)
            text = response.content
            parsed = self._parse_response(text)

            if parsed["type"] == "final_answer":
                step = {
                    "step_number": step_num + 1,
                    "step_type": "answer",
                    "content": parsed["thought"],
                    "answer": parsed["answer"],
                    "tokens_in": response.tokens_in,
                    "tokens_out": response.tokens_out,
                    "latency_ms": response.latency_ms,
                }
                steps.append(step)
                if self.on_step:
                    self.on_step(step)
                return {
                    "status": "completed",
                    "answer": parsed["answer"],
                    "steps": steps,
                }

            elif parsed["type"] == "tool_call":
                # Execute the tool
                tool = self.tools.get(parsed["action"])
                if tool:
                    tool_result = tool.execute(parsed["action_input"])
                else:
                    tool_result = f"Error: Unknown tool '{parsed['action']}'. Available tools: {', '.join(self.tools.keys())}"

                step = {
                    "step_number": step_num + 1,
                    "step_type": "tool_call",
                    "content": parsed["thought"],
                    "tool_name": parsed["action"],
                    "tool_input": parsed["action_input"],
                    "tool_output": tool_result,
                    "tokens_in": response.tokens_in,
                    "tokens_out": response.tokens_out,
                    "latency_ms": response.latency_ms,
                }
                steps.append(step)
                if self.on_step:
                    self.on_step(step)

                # Feed result back to the model
                messages.append({"role": "assistant", "content": text})
                messages.append(
                    {"role": "user", "content": f"Observation: {tool_result}"}
                )

            else:
                # Model didn't follow format — nudge it
                messages.append({"role": "assistant", "content": text})
                messages.append(
                    {
                        "role": "user",
                        "content": "Please respond with either a tool action or a Final Answer.",
                    }
                )

        return {"status": "max_steps_exceeded", "answer": None, "steps": steps}

    def _parse_response(self, text: str) -> dict:
        # Check for tool calls FIRST — models often output both Action and
        # Final Answer in the same response; we must execute the tool.
        action_match = re.search(r"Action:\s*(.+)", text)
        # Capture Action Input up to the next keyword or end of line — NOT re.DOTALL
        # to avoid swallowing Thought/Final Answer text that follows
        input_match = re.search(
            r"Action Input:\s*(.+?)(?:\n(?:Thought|Action|Final Answer|Observation):|$)",
            text,
            re.DOTALL,
        )
        thought_match = re.search(r"Thought:\s*(.+?)(?=Action:)", text, re.DOTALL)

        if action_match and input_match:
            return {
                "type": "tool_call",
                "thought": thought_match.group(1).strip() if thought_match else "",
                "action": action_match.group(1).strip(),
                "action_input": input_match.group(1).strip() if input_match else "",
            }

        if "Final Answer:" in text:
            thought = text.split("Final Answer:")[0].replace("Thought:", "").strip()
            answer = text.split("Final Answer:")[1].strip()
            return {"type": "final_answer", "thought": thought, "answer": answer}

        return {"type": "unparseable", "content": text}
