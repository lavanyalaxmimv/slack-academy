
def handle_app_mention(event, say, logger):
    message = event.get("text", "").lower()
    user = event.get("user", "there")

    logger.info("App mention received from %s", user)

    if "summar" in message:
        response = (
            "Thread summarisation is available in the "
            "MakeSense Academy Assistant. Open the Assistant "
            "and ask it to summarise your conversation."
        )
    else:
        response = (
            f"Hey <@{user}>! Academy Bot is online. "
            "Open the MakeSense Academy Assistant for help "
            "with orders, leave requests and discount approvals."
        )

    say(
        text=response,
        thread_ts=event.get("thread_ts") or event["ts"],
    )


def handle_direct_message(event, say, logger):
    # Ignore bot messages and message subtypes
    if event.get("subtype") or event.get("bot_id"):
        return

    user = event.get("user", "there")
    message = event.get("text", "").lower()

    logger.info("Direct message received from %s", user)

    if "order" in message:
        response = "For order management, use `/new-order-lm` or `/order-status-lm`."
    elif "leave" in message:
        response = "For leave requests, use `/leave-request-lm`."
    elif "discount" in message:
        response = "For discount requests, use `/discount-lm`."
    else:
        response = (
            f"Hey <@{user}>! Academy Bot is online. "
            "Ask me about orders, leave requests or discount approvals."
        )

    say(response)


def register(app):
    app.event("app_mention")(handle_app_mention)
    app.event("message")(handle_direct_message)
