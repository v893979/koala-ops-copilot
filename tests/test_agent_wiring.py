def test_root_agent_builds():
    from ops_copilot.agent import root_agent

    names = {a.name for a in root_agent.sub_agents}
    assert {"order_agent", "policy_agent", "action_agent"} <= names
    assert root_agent.before_model_callback is not None
