"""Failures observed in the final public simulation; no persona answers hard-coded."""
import pytest

from cs329z_hw1 import adapters
from cs329z_hw1.types import AgentConfig


@pytest.mark.parametrize("raw", [
    '<｜｜DSML｜｜ calls><｜｜DSML｜｜ invoke name="echo"></｜｜DSML｜｜ invoke></｜｜DSML｜｜ calls>',
    '<tool_call>{"name":"echo","args":{}}<tool_call>',
])
def test_native_tool_syntax_is_retried_not_finalized(scripted, raw):
    lm = scripted([raw, "A final answer."])
    session = adapters.run_agent_session(lm, [], AgentConfig())
    result = session.send("Please answer.")
    assert result.status == "done" and result.text == "A final answer."
    assert len(lm.calls) == 2
    assert any("Unsupported tool-call syntax" in m["content"] for m in lm.calls[1])
    assert not any(e["type"] == "tool_call" for e in session.transcript)


def test_compaction_retries_truncated_aux_without_losing_history():
    from cs329z_hw1.compaction import ContextBuilder
    from cs329z_hw1.llm import OutputTruncated
    from cs329z_hw1.tokens import count_message_tokens
    calls = []
    def aux(messages):
        calls.append(messages)
        if len(calls) == 1:
            raise OutputTruncated("", model="test", max_tokens=10, output_tokens=10)
        return "Remember the pending task."
    transcript = [{"type":"user","content":"old " * 2000},
                  {"type":"assistant","content":"Working."},
                  {"type":"user","content":"Current task"}]
    original = [dict(e) for e in transcript]
    config = AgentConfig(context_budget=800, aux_lm=aux)
    messages = ContextBuilder().build(transcript, "System", "Current task", config)
    assert len(calls) >= 2
    assert calls[0][1]["content"] == calls[1][1]["content"]
    assert all(count_message_tokens(c) <= 800 for c in calls)
    assert count_message_tokens(messages) <= 800
    assert transcript == original
