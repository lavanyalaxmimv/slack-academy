import json
from unittest.mock import Mock

from listeners import orderflow


def test_step1_view():
    result = orderflow.step1_view()

    assert result["type"] == "modal"
    assert result["callback_id"] == "order_step1"
    assert result["title"]["text"] == "New order: step 1 of 2"

    options = result["blocks"][0]["element"]["options"]
    assert len(options) > 0
    assert all("value" in option for option in options)


def test_step2_view():
    result = orderflow.step2_view("Sharma Traders")

    assert result["type"] == "modal"
    assert result["callback_id"] == "order_step2"

    metadata = json.loads(result["private_metadata"])
    assert metadata["customer"] == "Sharma Traders"

    options = result["blocks"][1]["element"]["options"]
    assert all("value" in option for option in options)


def test_open_flow():
    ack = Mock()
    client = Mock()
    command = {"trigger_id": "TRIGGER123"}

    orderflow.open_flow(ack, command, client)

    ack.assert_called_once()
    client.views_open.assert_called_once()

    kwargs = client.views_open.call_args.kwargs
    assert kwargs["trigger_id"] == "TRIGGER123"
    assert kwargs["view"]["callback_id"] == "order_step1"


def test_handle_step1():
    ack = Mock()

    view = {
        "state": {
            "values": {
                "customer_block": {
                    "customer": {"selected_option": {"value": "Sharma Traders"}}
                }
            }
        }
    }

    orderflow.handle_step1(ack, view)

    kwargs = ack.call_args.kwargs
    assert kwargs["response_action"] == "push"

    metadata = json.loads(kwargs["view"]["private_metadata"])
    assert metadata["customer"] == "Sharma Traders"


def test_handle_step2_without_products():
    ack = Mock()
    client = Mock()

    view = {
        "private_metadata": json.dumps({"customer": "Sharma Traders"}),
        "state": {"values": {"products_block": {"products": {"selected_options": []}}}},
    }

    body = {"user": {"id": "U_REQUESTER"}}

    orderflow.handle_step2(ack, view, body, client)

    kwargs = ack.call_args.kwargs
    assert kwargs["response_action"] == "errors"
    assert "products_block" in kwargs["errors"]

    client.chat_postMessage.assert_not_called()


def test_handle_step2_with_products():
    ack = Mock()
    client = Mock()

    view = {
        "private_metadata": json.dumps({"customer": "Sharma Traders"}),
        "state": {
            "values": {
                "products_block": {
                    "products": {
                        "selected_options": [
                            {"value": "Product A"},
                            {"value": "Product B"},
                        ]
                    }
                }
            }
        },
    }

    body = {"user": {"id": "U_REQUESTER"}}

    orderflow.handle_step2(ack, view, body, client)

    ack.assert_called_once_with(response_action="clear")
    client.chat_postMessage.assert_called_once()

    message = client.chat_postMessage.call_args.kwargs
    assert message["channel"] == "U_REQUESTER"
    assert "Sharma Traders" in message["text"]
    assert "Product A" in message["text"]
    assert "Product B" in message["text"]
