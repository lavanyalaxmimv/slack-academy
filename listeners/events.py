
def handle_app_mention(event, say, logger):
    user = event.get("user", "there")
    logger.info("App mention received")
    say(f"Hey <@{user}>! Academy Bot is online. How can I help?")


def handle_message(event, say, logger):
    # Handle direct messages only
    if event.get("channel_type") != "im":
        return

    # Ignore bot messages and message edits
    if event.get("subtype") or event.get("bot_id"):
        return

    logger.info("Agent DM received")

    say(
        text=(
            "I'm Academy Bot, running in Lab 8.1 demonstration mode. "
            "AI integration will be added in Lab 8.2."
        ),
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
