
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
def respond_to_user(say, logger):
    logger.info("Assistant received a user message")

    say(
        "I'm currently running in Lab 8.1 demonstration mode. "
        "AI integration will be added in Lab 8.2."
    )
