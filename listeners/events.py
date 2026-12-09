def handle_app_mention(event, say, logger):
    message = event.get("text", "").lower()
    user = event.get("user", "there")

    if "summar" in message:
        say(
            text=(
                "Thread summarisation is available in the "
                "MakeSense Academy Assistant. Open the Assistant "
                "and ask it to summarise your conversation."
            ),
            thread_ts=event.get("thread_ts") or event["ts"],
        )
        return

    say(
        text=(
            f"Hey <@{user}>! Academy Bot is online. "
            "Open the MakeSense Academy Assistant for help "
            "with orders, leave requests and discount approvals."
        ),
        thread_ts=event.get("thread_ts") or event["ts"],
    )


def register(app):
    app.event("app_mention")(handle_app_mention)
