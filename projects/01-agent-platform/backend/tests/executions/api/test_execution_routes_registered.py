from agent_platform.main import app


def test_execution_submit_and_status_routes_are_mounted() -> None:
    paths = {route.path for route in app.routes}

    assert "/api/v1/agents/{agent_id}/executions" in paths
    assert "/api/v1/executions/{execution_id}" in paths
