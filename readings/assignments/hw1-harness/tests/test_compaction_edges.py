import copy
import pytest
from cs329z_hw1.compaction import ContextBuilder, ContextBudgetError
from cs329z_hw1.tokens import count_message_tokens
from cs329z_hw1.types import AgentConfig


def test_auxiliary_calls_bounded_and_incremental_history_not_replayed():
    calls = []
    def aux(messages):
        calls.append(copy.deepcopy(messages))
        return "Keep budget 750 and city Seattle."
    config = AgentConfig(context_budget=500, aux_lm=aux)
    events = [{"type": "user", "content": "Budget 750, city Seattle."},
              {"type": "tool_result", "content": "x" * 12000},
              {"type": "assistant", "content": "Observed."}]
    snapshot = copy.deepcopy(events)
    builder = ContextBuilder()
    messages = builder.build(events, "Assistant", events[0]["content"], config)
    assert calls
    assert all(count_message_tokens(c) <= 500 for c in calls)
    assert count_message_tokens(messages) <= 500
    assert events == snapshot
    before = len(calls)
    events.append({"type": "user", "content": "Continue"})
    builder.build(events, "Assistant", "Continue", config)
    assert len(calls) == before
    assert "Seattle" in builder.summary


def test_unusable_budget_and_missing_aux_fail_before_model_call():
    builder = ContextBuilder()
    with pytest.raises(ContextBudgetError):
        builder.build([], "x" * 4000, "request", AgentConfig(context_budget=20))
    with pytest.raises(ContextBudgetError, match="aux_lm"):
        builder.build([{"type": "assistant", "content": "x" * 10000}],
                      "Assistant", "request", AgentConfig(context_budget=500))


def test_auxiliary_failure_does_not_commit_summary_boundary():
    def broken(messages):
        raise RuntimeError("provider failed")
    builder = ContextBuilder()
    with pytest.raises(RuntimeError):
        builder.build([{"type": "assistant", "content": "x" * 10000}],
                      "Assistant", "request", AgentConfig(context_budget=500, aux_lm=broken))
    assert builder.covered == 0
    assert builder.summary == ""


def test_latest_observation_survives_compaction_verbatim():
    observation = "LATEST-OBSERVATION " * 80
    events = [{"type": "user", "content": "request"},
              {"type": "assistant", "content": "old " * 2000},
              {"type": "tool_result", "content": observation}]
    config = AgentConfig(context_budget=500, aux_lm=lambda messages: "Earlier history.")
    messages = ContextBuilder().build(events, "Assistant", "request", config)
    assert any(message["content"] == observation for message in messages)
    assert count_message_tokens(messages) <= 500


def test_session_compaction_falls_back_to_main_model(scripted):
    from cs329z_hw1 import adapters
    calls = []
    def model(messages):
        calls.append(copy.deepcopy(messages))
        return "Summary." if "Summarize historical" in messages[0]["content"] else "Done."
    session = adapters.run_agent_session(model, [], AgentConfig(context_budget=500))
    session.transcript.append({"type": "assistant", "content": "old " * 2000})
    assert session.send("Continue").status == "done"
    assert len(calls) > 1
    assert all(count_message_tokens(messages) <= 500 for messages in calls)


def test_large_tool_result_fits_complete_next_prompt(scripted, canned_aux):
    from cs329z_hw1 import adapters
    from tests.fixture_tools import make_fixture_tools
    model = scripted([{"tool_call": {"name": "big_output", "args": {"n_lines": 3000}}}, "Done."])
    session = adapters.run_agent_session(model, make_fixture_tools().tools,
                                        AgentConfig(context_budget=4000, aux_lm=canned_aux))
    assert session.send("Print output. " + "request " * 200).status == "done"
    result = next(event for event in session.transcript if event["type"] == "tool_result")
    assert any(message["content"] == result["content"] for message in model.calls[1])
    assert all(count_message_tokens(messages) <= 4000 for messages in model.calls)


def test_impossible_latest_result_fails_without_summarizing_it():
    calls = []
    builder = ContextBuilder()
    events = [{"type": "assistant", "content": "Call tool"},
              {"type": "tool_result", "content": "x" * 4000}]
    config = AgentConfig(context_budget=500, aux_lm=lambda messages: calls.append(messages))
    with pytest.raises(ContextBudgetError):
        builder.build(events, "Assistant", "request", config)
    assert calls == []
    assert builder.covered == 0
