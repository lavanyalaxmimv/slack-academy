
from services import config
from services.leave import request_blocks


def leave_request(ack, command, client, respond):
    ack()
    details = command["text"].strip()
    if not details:
        respond(
            "Please add your dates and reason, for example: "
            "/leave-request-lm 12-13 Nov, family function"
        )
        return

    requester = command["user_id"]
    client.chat_postMessage(
        channel=config.NEW_MANAGERS_CHANNEL_ID,
        text=f"Leave request from <@{requester}>: {details}",
        blocks=request_blocks(requester, details),
    )
    respond("Your leave request has been sent to the managers.")


def register(app):
    app.command("/leave-request-lm")(leave_request)
