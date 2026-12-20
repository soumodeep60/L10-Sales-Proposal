from app.supervisor_graph import AGENT_PERMISSIONS, supervisor


def test_supervisor_routes_to_three_specialists():
    assert supervisor({"question": "Find past wins", "turns": 0, "steps": []})["route"] == "retriever"
    assert supervisor({"question": "Build a quote", "turns": 0, "steps": []})["route"] == "analyst"
    assert supervisor({"question": "Send proposal", "turns": 0, "steps": []})["route"] == "actioner"


def test_specialist_permissions_are_least_privilege():
    assert "send_proposal" not in AGENT_PERMISSIONS["Retriever"]
    assert "send_proposal" not in AGENT_PERMISSIONS["Analyst"]
    assert "send_proposal" in AGENT_PERMISSIONS["Actioner"]
