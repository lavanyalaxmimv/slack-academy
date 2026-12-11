from unittest.mock import Mock

import pytest

from listeners import actions, commands, discount, orderstatus


@pytest.fixture
def slack_mocks():
    return {
        "ack": Mock(),
        "respond": Mock(),
        "client": Mock(),
    }


# -------------------------
# Order status tests
# -------------------------


def test_order_status_valid_id(slack_mocks, monkeypatch):
    command = {"text": "1001"}

    monkeypatch.setattr(
        orderstatus,
        "get_order",
        lambda order_id: {
            "order_id": "1001",
            "status": "Packed, dispatching today",
            "credit_ok": True,
        },
    )

    orderstatus.order_status_command(
        slack_mocks["ack"],
        command,
        slack_mocks["respond"],
    )

    slack_mocks["ack"].assert_called_once()
    assert slack_mocks["respond"].call_count == 2

    first_response = slack_mocks["respond"].call_args_list[0].kwargs
    assert first_response["text"] == "Checking order status..."
    assert first_response["response_type"] == "ephemeral"

    final_response = slack_mocks["respond"].call_args_list[1].kwargs
    assert "Order #1001" in final_response["text"]
    assert "blocks" in final_response


def test_order_status_invalid_id(slack_mocks, monkeypatch):
    command = {"text": "9999"}

    def missing_order(order_id):
        raise orderstatus.OrderNotFound(order_id)

    monkeypatch.setattr(orderstatus, "get_order", missing_order)

    orderstatus.order_status_command(
        slack_mocks["ack"],
        command,
        slack_mocks["respond"],
    )

    slack_mocks["ack"].assert_called_once()
    assert slack_mocks["respond"].call_count == 2

    final_response = slack_mocks["respond"].call_args_list[1].args[0]
    assert "9999" in final_response
    assert "not found" in final_response.lower()


# -------------------------
# Leave request tests
# -------------------------


def test_leave_request_empty_details(slack_mocks):
    command = {
        "text": "   ",
        "user_id": "U123",
    }

    commands.leave_request(
        slack_mocks["ack"],
        command,
        slack_mocks["client"],
        slack_mocks["respond"],
    )

    slack_mocks["ack"].assert_called_once()
    slack_mocks["client"].chat_postMessage.assert_not_called()
    assert "Please add your dates" in (slack_mocks["respond"].call_args.args[0])


def test_leave_request_submission(slack_mocks, monkeypatch):
    monkeypatch.setattr(
        commands.config,
        "NEW_MANAGERS_CHANNEL_ID",
        "C_MANAGERS",
    )

    monkeypatch.setattr(
        commands,
        "request_blocks",
        Mock(return_value=[]),
    )

    command = {
        "text": "12-13 Dec, family function",
        "user_id": "U123",
    }

    commands.leave_request(
        slack_mocks["ack"],
        command,
        slack_mocks["client"],
        slack_mocks["respond"],
    )

    slack_mocks["client"].chat_postMessage.assert_called_once()

    call = slack_mocks["client"].chat_postMessage.call_args.kwargs
    assert call["channel"] == "C_MANAGERS"
    assert "U123" in call["text"]

    assert "sent to the managers" in (slack_mocks["respond"].call_args.args[0])


# -------------------------
# Leave approval tests
# -------------------------


def approval_body():
    return {
        "user": {"id": "U_MANAGER"},
        "team": {"id": "T_WORKSPACE"},
        "channel": {"id": "C_LEAVE"},
        "message": {
            "ts": "123.456",
            "blocks": [
                {
                    "type": "section",
                    "text": {"type": "mrkdwn", "text": "Leave request"},
                },
                {"type": "actions", "elements": []},
            ],
        },
    }


def test_leave_approval_by_manager(slack_mocks, monkeypatch):
    monkeypatch.setattr(actions, "is_manager", lambda team_id, user_id: True)

    actions.approve(
        slack_mocks["ack"],
        approval_body(),
        slack_mocks["client"],
        slack_mocks["respond"],
        {"value": "U_REQUESTER"},
    )

    slack_mocks["ack"].assert_called_once()
    slack_mocks["client"].chat_update.assert_called_once()
    slack_mocks["client"].chat_postMessage.assert_called_once()

    update = slack_mocks["client"].chat_update.call_args.kwargs
    assert "approved" in update["text"].lower()

    notification = slack_mocks["client"].chat_postMessage.call_args.kwargs
    assert notification["channel"] == "U_REQUESTER"


def test_leave_approval_by_non_manager(slack_mocks, monkeypatch):
    monkeypatch.setattr(actions, "is_manager", lambda team_id, user_id: False)

    actions.approve(
        slack_mocks["ack"],
        approval_body(),
        slack_mocks["client"],
        slack_mocks["respond"],
        {"value": "U_REQUESTER"},
    )

    slack_mocks["ack"].assert_called_once()
    slack_mocks["respond"].assert_called_once()
    slack_mocks["client"].chat_update.assert_not_called()
    slack_mocks["client"].chat_postMessage.assert_not_called()


def discount_view(
    account="Sharma Traders",
    value="250000",
    percentage="12",
    reason="Customer retention",
):
    return {
        "state": {
            "values": {
                "account_block": {"account": {"value": account}},
                "value_block": {"value": {"value": value}},
                "discount_block": {"discount": {"value": percentage}},
                "reason_block": {"reason": {"value": reason}},
            }
        }
    }


def discount_body():
    return {
        "team": {"id": "T_WORKSPACE"},
        "user": {"id": "U_REQUESTER"},
    }


def test_discount_validation_errors(slack_mocks):
    discount.handle_submission(
        slack_mocks["ack"],
        discount_body(),
        discount_view(account="", value="0", percentage="45", reason="Short"),
        slack_mocks["client"],
    )

    kwargs = slack_mocks["ack"].call_args.kwargs

    assert kwargs["response_action"] == "errors"
    assert "account_block" in kwargs["errors"]
    assert "value_block" in kwargs["errors"]
    assert "discount_block" in kwargs["errors"]
    assert "reason_block" in kwargs["errors"]

    slack_mocks["client"].chat_postMessage.assert_not_called()


def test_discount_auto_approval(slack_mocks, monkeypatch):
    monkeypatch.setattr(
        discount,
        "add_request",
        lambda *args: {
            "id": 101,
            "account": "Sharma Traders",
            "requester": "U_REQUESTER",
            "value": 250000,
            "discount": 12,
            "reason": "Customer retention",
        },
    )

    discount.handle_submission(
        slack_mocks["ack"],
        discount_body(),
        discount_view(),
        slack_mocks["client"],
    )

    slack_mocks["ack"].assert_called_once()
    assert slack_mocks["client"].chat_postMessage.call_count == 1

    message = slack_mocks["client"].chat_postMessage.call_args.kwargs
    assert "approved automatically" in message["text"]


def test_discount_requires_manager_approval(slack_mocks, monkeypatch):
    monkeypatch.setattr(
        discount.config,
        "APPROVALS_CHANNEL_NAME",
        "discount-approvals",
    )

    monkeypatch.setattr(
        discount,
        "add_request",
        lambda *args: {
            "id": 102,
            "account": "Sharma Traders",
            "requester": "U_REQUESTER",
            "value": 250000,
            "discount": 20,
            "reason": "Strategic customer retention",
        },
    )

    discount.handle_submission(
        slack_mocks["ack"],
        discount_body(),
        discount_view(percentage="20", reason="Strategic customer retention"),
        slack_mocks["client"],
    )

    assert slack_mocks["client"].chat_postMessage.call_count == 2

    first_message = slack_mocks["client"].chat_postMessage.call_args_list[0].kwargs
    assert first_message["channel"] == "#discount-approvals"
    assert "needs approval" in first_message["text"]


def test_discount_approval_by_manager(slack_mocks, monkeypatch):
    record = {
        "id": 102,
        "status": "pending",
        "requester": "U_REQUESTER",
        "account": "Sharma Traders",
    }

    monkeypatch.setattr(discount, "is_manager", lambda team, user: True)
    monkeypatch.setattr(discount, "get_request", lambda *args: record)
    monkeypatch.setattr(discount, "set_status", Mock())

    body = discount_body()
    body.update(
        {
            "user": {"id": "U_MANAGER"},
            "channel": {"id": "C_APPROVALS"},
            "message": {
                "ts": "123.456",
                "blocks": [
                    {"type": "section"},
                    {"type": "actions"},
                ],
            },
        }
    )

    discount.approve(
        slack_mocks["ack"],
        body,
        slack_mocks["client"],
        slack_mocks["respond"],
        {"value": "102"},
    )

    discount.set_status.assert_called_once_with(
        "T_WORKSPACE", 102, "approved", "U_MANAGER"
    )
    slack_mocks["client"].chat_update.assert_called_once()
    slack_mocks["client"].chat_postMessage.assert_called_once()


def test_discount_rejected_by_manager(slack_mocks, monkeypatch):
    record = {
        "id": 103,
        "status": "pending",
        "requester": "U_REQUESTER",
        "account": "Gupta Stores",
    }

    monkeypatch.setattr(discount, "is_manager", lambda team, user: True)
    monkeypatch.setattr(discount, "get_request", lambda *args: record)
    monkeypatch.setattr(discount, "set_status", Mock())

    body = discount_body()
    body.update(
        {
            "user": {"id": "U_MANAGER"},
            "channel": {"id": "C_APPROVALS"},
            "message": {
                "ts": "123.456",
                "blocks": [
                    {"type": "section"},
                    {"type": "actions"},
                ],
            },
        }
    )

    discount.reject(
        slack_mocks["ack"],
        body,
        slack_mocks["client"],
        slack_mocks["respond"],
        {"value": "103"},
    )

    discount.set_status.assert_called_once_with(
        "T_WORKSPACE", 103, "rejected", "U_MANAGER"
    )
    slack_mocks["client"].chat_update.assert_called_once()
    slack_mocks["client"].chat_postMessage.assert_called_once()


def test_discount_decision_by_non_manager(slack_mocks, monkeypatch):
    monkeypatch.setattr(discount, "is_manager", lambda team, user: False)

    body = discount_body()
    body["user"] = {"id": "U_EMPLOYEE"}

    discount.approve(
        slack_mocks["ack"],
        body,
        slack_mocks["client"],
        slack_mocks["respond"],
        {"value": "102"},
    )

    slack_mocks["ack"].assert_called_once()
    slack_mocks["respond"].assert_called_once()
    slack_mocks["client"].chat_update.assert_not_called()
    slack_mocks["client"].chat_postMessage.assert_not_called()
