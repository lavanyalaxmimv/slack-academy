import logging

from services.erp import ErpError, OrderNotFound, get_order

log = logging.getLogger(__name__)


def order_status_command(ack, command, respond):
    ack()

    order_id = command.get("text", "").strip()

    if not order_id:
        respond("Please provide an order ID. Example: `/order-status-lm 1001`")
        return

    try:
        order = get_order(order_id)

        credit_status = (
            "Approved" if order["credit_ok"] else "On credit hold"
        )

        respond(
            blocks=[
                {
                    "type": "header",
                    "text": {
                        "type": "plain_text",
                        "text": f"Order #{order['order_id']}",
                    },
                },
                {
                    "type": "section",
                    "fields": [
                        {
                            "type": "mrkdwn",
                            "text": f"*Order Status*\n{order['status']}",
                        },
                        {
                            "type": "mrkdwn",
                            "text": f"*Credit Status*\n{credit_status}",
                        },
                    ],
                },
            ],
            text=f"Order #{order['order_id']}: {order['status']}",
        )

    except OrderNotFound:
        respond(f"Order `{order_id}` was not found.")

    except ErpError as e:
        log.error("order_lookup_failed order_id=%s error=%s", order_id, e)
        respond("Unable to retrieve the order status right now. Please try again later.")


def register(app):
    app.command("/order-status-lm")(order_status_command)