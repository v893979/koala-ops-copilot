def test_root_agent_builds():
    from ops_copilot.agent import root_agent

    assert {a.name for a in root_agent.sub_agents} == {"order_agent"}
