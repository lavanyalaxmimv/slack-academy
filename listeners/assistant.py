
from slack_bolt import Assistant


assistant = Assistant()


@assistant.thread_started
def start_assistant_thread(say, set_suggested_prompts, logger):
    logger.info("Assistant thread started")

    say(
        "Hello! I'm MakeSense Academy Assistant. "
        "I can help you explore our Slack Academy workflows."
    )

    set_suggested_prompts(
        prompts=[
            {
                "title": "Order management",
                "message": "How does our order management workflow work?",
            },
            {
                "title": "Leave management",
                "message": "Explain our leave request and approval workflow.",
            },
            {
                "title": "Discount approvals",
                "message": "How does our discount approval process work?",
            },
        ]
    )


@assistant.user_message


def respond_to_user(client, context, payload, say, set_status, logger):
    message = payload.get("text", "").lower()

    # LAB 8.3 - Thread summariser
    if "summar" in message or "summary" in message:
        try:
            set_status(status="Summarising the conversation...")

            result = client.conversations_replies(
                channel=context.channel_id,
                ts=context.thread_ts,
                oldest=context.thread_ts,
                limit=100,
            )

            messages = result.get("messages", [])
            discussion = []

            for item in messages:
                text = item.get("text", "").strip()

                if not text or item.get("bot_id"):
                    continue

                if "summarize" in text.lower() or "summary" in text.lower():
                    continue

                if text not in discussion:
                    discussion.append(text)

            if not discussion:
                say("There isn't enough conversation to summarise yet.")
                return

            summary = "\n".join(
                f"• {item}" for item in discussion[:5]
            )

            if len(discussion) > 5:
                summary += f"\n• And {len(discussion) - 5} more messages."

            say(
                text=(
                    "*Thread Summary*\n\n"
                    f"*Messages analysed:* {len(discussion)}\n\n"
                    f"*Main discussion points:*\n{summary}"
                )
            )

        except Exception:
            logger.exception("Thread summarisation failed")
            say("Sorry, I couldn't summarise this thread.")
        return

    # LAB 8.4 - Mini Knowledge Agent

    if "order" in message:
        response = (
            "*Order Management*\n\n"
            "• Create an order using `/new-order-lm`.\n"
            "• Check an order using `/order-status-lm` followed by its ID.\n"
            "• The system retrieves order details from OrderRepository.\n\n"
            "Example order IDs: 1001, 1002 and 1003."
        )

    elif "leave" in message:
        response = (
            "*Leave Management*\n\n"
            "• Submit a request using `/leave-request-lm`.\n"
            "• Include your dates and reason.\n"
            "• The request is sent to the managers' channel.\n"
            "• Only managers configured for that workspace can approve or reject it.\n"
            "• The requester receives a notification of the decision."
        )

    elif "discount" in message:
        response = (
            "*Discount Approval Workflow*\n\n"
            "• Submit a request using `/discount-lm`.\n"
            "• Discounts up to 15% are automatically approved.\n"
            "• Discounts above 15% require manager approval.\n"
            "• The maximum permitted discount is 40%.\n"
            "• Only configured workspace managers can approve or reject requests.\n"
            "• Requests are stored separately for each workspace."
        )

    else:
        response = (
            "Hello! I'm MakeSense Academy Assistant. 👋\n\n"
            "I can answer questions about:\n"
            "• Order management\n"
            "• Leave requests and approvals\n"
            "• Discount policies and approvals\n"
            "• Thread summarisation\n\n"
            "What would you like to know?"
        )

    logger.info("Knowledge Agent responded")
    say(response)

