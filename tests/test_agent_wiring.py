def test_root_agent_builds():
    from ops_copilot.agent import root_agent

    assert root_agent.name == "ops_coordinator"
