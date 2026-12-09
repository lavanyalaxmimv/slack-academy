from unittest.mock import Mock

from listeners import home


def sample_requests():
    return [
        {
            "id": 1,
            "account": "Sharma Traders",
            "discount": 20,
            "value": 250000,
            "requester": "U_USER1",
            "status": "pending",
        },
        {
            "id": 2,
            "account": "Gupta Stores",
            "discount": 10,
            "value": 100000,
            "requester": "U_USER2",
            "status": "approved",
        },
        {
            "id": 3,
            "account": "ABC Ltd",
            "discount": 15,
            "value": 150000,
            "requester": "U_USER1",
            "status": "rejected",
        },
    ]


def test_request_lines():
    result = home.request_lines(sample_requests())

    assert "Sharma Traders" in result
    assert "20%" in result
    assert "U_USER1" in result


def test_list_section_with_items():
    result = home.list_section("Pending requests", sample_requests(), "Nothing pending")

    assert len(result) == 1
    assert "Pending requests" in result[0]["text"]["text"]
    assert "Sharma Traders" in result[0]["text"]["text"]


def test_list_section_empty():
    result = home.list_section("Pending requests", [], "Nothing pending")

    assert len(result) == 2
    assert "Pending requests" in result[0]["text"]["text"]
    assert "Nothing pending" in result[1]["elements"][0]["text"]


def test_build_home_for_manager(monkeypatch):
    monkeypatch.setattr(home, "all_requests", lambda team_id: sample_requests())
    monkeypatch.setattr(home, "is_manager", lambda team_id, user_id: True)

    result = home.build_home("U_USER1", "T_WORKSPACE")

    assert result["type"] == "home"

    blocks_text = str(result["blocks"])

    assert "Total requests" in blocks_text
    assert "Pending" in blocks_text
    assert "Approved" in blocks_text
    assert "Rejected" in blocks_text
    assert "15.0%" in blocks_text
    assert "Awaiting your approval" in blocks_text
    assert "Your pending requests" in blocks_text


def test_build_home_for_regular_user(monkeypatch):
    monkeypatch.setattr(home, "all_requests", lambda team_id: sample_requests())
    monkeypatch.setattr(home, "is_manager", lambda team_id, user_id: False)

    result = home.build_home("U_USER1", "T_WORKSPACE")

    blocks_text = str(result["blocks"])

    assert "Your pending requests" in blocks_text
    assert "Awaiting your approval" not in blocks_text


def test_build_home_with_no_requests(monkeypatch):
    monkeypatch.setattr(home, "all_requests", lambda team_id: [])
    monkeypatch.setattr(home, "is_manager", lambda team_id, user_id: False)

    result = home.build_home("U_USER1", "T_WORKSPACE")

    blocks_text = str(result["blocks"])

    assert "0.0%" in blocks_text
    assert "You have no pending requests." in blocks_text


def test_app_home_opened_ignores_other_tabs():
    client = Mock()

    home.app_home_opened(
        {"tab": "messages", "user": "U_USER1"},
        {"team_id": "T_WORKSPACE"},
        client,
    )

    client.views_publish.assert_not_called()


def test_app_home_opened_publishes_home(monkeypatch):
    client = Mock()
    monkeypatch.setattr(home, "publish_home", Mock())

    home.app_home_opened(
        {"tab": "home", "user": "U_USER1"},
        {"team_id": "T_WORKSPACE"},
        client,
    )

    home.publish_home.assert_called_once_with(client, "U_USER1", "T_WORKSPACE")


def test_publish_home():
    client = Mock()
    expected_view = {"type": "home", "blocks": []}

    original = home.build_home
    try:
        home.build_home = Mock(return_value=expected_view)

        home.publish_home(client, "U_USER1", "T_WORKSPACE")

        client.views_publish.assert_called_once_with(
            user_id="U_USER1",
            view=expected_view,
        )
    finally:
        home.build_home = original


def test_refresh():
    ack = Mock()
    client = Mock()
    client.views_publish.return_value = {"ok": True}

    body = {
        "user": {"id": "U_USER1"},
        "team": {"id": "T_WORKSPACE"},
    }

    home.refresh(ack, body, client)

    ack.assert_called_once()
    client.views_publish.assert_called_once()
    assert client.views_publish.call_args.kwargs["user_id"] == "U_USER1"
