import json

from services.catlog import customers, products_for


def _option(text: str) -> dict:
    return {"text": {"type": "plain_text", "text": text}, "value": text}


def step1_view() -> dict:
    return {
        "type": "modal",
        "callback_id": "order_step1",
        "title": {"type": "plain_text", "text": "New order: step 1 of 2"},
        "submit": {"type": "plain_text", "text": "Next"},
        "close": {"type": "plain_text", "text": "Cancel"},
        "blocks": [
            {
                "type": "input",
                "block_id": "customer_block",
                "label": {"type": "plain_text", "text": "Customer"},
                "element": {
                    "type": "static_select",
                    "action_id": "customer",
                    "placeholder": {"type": "plain_text", "text": "Choose a customer"},
                    "options": [_option(c) for c in customers()],
                },
            }
        ],
    }


def step2_view(customer: str) -> dict:
    return {
        "type": "modal",
        "callback_id": "order_step2",
        "private_metadata": json.dumps({"customer": customer}),
        "title": {"type": "plain_text", "text": "New order: step 2 of 2"},
        "submit": {"type": "plain_text", "text": "Place order"},
        "close": {"type": "plain_text", "text": "Back"},
        "blocks": [
            {
                "type": "section",
                "text": {"type": "mrkdwn", "text": f"Customer: *{customer}*"},
            },
            {
                "type": "input",
                "block_id": "products_block",
                "optional": True,
                "label": {"type": "plain_text", "text": "Product lines"},
                "element": {
                    "type": "checkboxes",
                    "action_id": "products",
                    "options": [_option(p) for p in products_for(customer)],
                },
            },
        ],
    }


def open_flow(ack, command, client):
    ack()
    client.views_open(trigger_id=command["trigger_id"], view=step1_view())


def handle_step1(ack, view):
    values = view["state"]["values"]
    customer = values["customer_block"]["customer"]["selected_option"]["value"]
    ack(response_action="push", view=step2_view(customer))


def handle_step2(ack, view, body, client):
    customer = json.loads(view["private_metadata"])["customer"]
    chosen = view["state"]["values"]["products_block"]["products"]["selected_options"]
    products = [o["value"] for o in chosen]

    if not products:
        ack(
            response_action="errors",
            errors={"products_block": "Pick at least one product line."},
        )
        return

    ack(response_action="clear")
    client.chat_postMessage(
        channel=body["user"]["id"],
        text=f"Order summary for *{customer}*: " + ", ".join(products),
    )


def register(app):
    app.command("/new-order-lm")(open_flow)
    app.view("order_step1")(handle_step1)
    app.view("order_step2")(handle_step2)
