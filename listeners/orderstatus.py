
import logging

from services.erp import ErpError, OrderNotFound, get_order

log = logging.getLogger(__name__)


def order_status_command(ack, command, respond):
    ack()

    order_id = command.get("text", "").strip()
    log.info("ORDER_COMMAND_RECEIVED order_id=%s", order_id)

    if not order_id:
        respond("Please provide an order ID. Example: `/order-status-lm 1001`")
        return

    respond(
        text="Checking order status...",
        response_type="ephemeral",
        replace_original=False,
    )

    try:
        log.info("ERP_LOOKUP_STARTED order_id=%s", order_id)
        order = get_order(order_id)
        log.info("ERP_LOOKUP_SUCCESS order_id=%s", order_id)

        credit_status = "Approved" if order["credit_ok"] else "On credit hold"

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
        log.info("ORDER_RESPONSE_SENT order_id=%s", order_id)

    except OrderNotFound:
        log.warning("ERP_ORDER_NOT_FOUND order_id=%s", order_id)
        respond(f"Order `{order_id}` was not found.")

    except ErpError as e:
        log.error("ERP_LOOKUP_FAILED order_id=%s error=%s", order_id, e)
        respond("Unable to retrieve the order status right now. Please try again later.")

    except Exception:
        log.exception("ORDER_COMMAND_UNEXPECTED_ERROR order_id=%s", order_id)
        respond("Something went wrong while retrieving the order.")


def register(app):
    app.command("/order-status-lm")(order_status_command)
