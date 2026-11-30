
def handle_app_mention(event, say, client, logger):
    message = event.get("text", "").lower()

    # Normal greeting when the bot is mentioned
    if "summar" not in message:
        user = event.get("user", "there")
        say(f"Hey <@{user}>! Academy Bot is online. How can I help?")
        return

    # Summarisation must be requested inside a thread
    thread_ts = event.get("thread_ts")

    if not thread_ts:
        say(
            text="Please mention me inside a conversation thread "
                 "with 'summarize this thread'.",
            thread_ts=event["ts"],
        )
        return

    try:
        result = client.conversations_replies(
            channel=event["channel"],
            ts=thread_ts,
            limit=100,
        )

        messages = result.get("messages", [])

        logger.info("Retrieved %s thread messages", len(messages))

        say(
            text=f"I retrieved {len(messages)} messages. "
                 "Thread summarisation is being prepared!",
            thread_ts=thread_ts,
        )

    except Exception:
        logger.exception("Failed to retrieve thread messages")
        say(
            text="Sorry, I couldn't retrieve this thread. "
                 "Please check my channel permissions.",
            thread_ts=thread_ts,
        )


def handle_message(event, say, logger):
    # Handle direct messages only
    if event.get("channel_type") != "im":
        return

    # Ignore bot messages and message edits
    if event.get("subtype") or event.get("bot_id"):
        return

    message = event.get("text", "").lower()

    if "order" in message:
        response = (
            "📦 **Order Management**\n"
            "You can create a new order using `/new-order-lm` "
            "and check its status using `/order-status-lm`."
        )

    elif "leave" in message:
        response = (
            "📅 **Leave Management**\n"
            "Submit a leave request using `/leave-request-lm`. "
            "Your manager can approve or reject the request."
        )

    elif "discount" in message:
        response = (
            "💰 **Discount Management**\n"
            "Use `/discount-lm` to submit a discount request. "
            "Managers can review and approve or reject it."
        )

    else:
        response = (
            "Hey! I'm MakeSense Academy Assistant. 👋\n"
            "I can help with:\n"
            "• Order management\n"
            "• Leave management\n"
            "• Discount approvals\n\n"
            "Try asking me about one of these topics!"
        )

    logger.info("Agent DM received")

    say(
        text=response,
        thread_ts=event.get("thread_ts") or event["ts"],
    )
def handle_app_home_opened(event, client, logger):
    if event.get("tab") != "messages":
        return

    try:
        client.assistant_threads_setSuggestedPrompts(
            channel_id=event["channel"],
            title="How can I help you today?",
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
                    "message": "Explain our discount approval process.",
                },
            ],
        )
        logger.info("Suggested prompts published")

    except Exception:
        logger.exception("Failed to publish suggested prompts")

def register(app):
    app.event("app_mention")(handle_app_mention)
    app.event("message")(handle_message)
    app.event("app_home_opened")(handle_app_home_opened)
