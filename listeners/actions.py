import logging

from services.leave import is_manager

log = logging.getLogger("academy.leave")


def decide(ack, body, client, respond, action, approved):
    ack()

    manager = body["user"]["id"]
    requester = action["value"]

    log.info(
        "LEAVE_DECISION_STARTED manager=%s requester=%s approved=%s",
        manager, requester, approved
    )

    if not is_manager(body["team"]["id"], manager):
        log.warning("LEAVE_DECISION_UNAUTHORIZED manager=%s", manager)
        respond(
            text="Sorry, only listed managers can approve or reject leave requests.",
            replace_original=False,
            response_type="ephemeral",
        )
        return

    try:
        blocks = body["message"]["blocks"]

        if not any(b["type"] == "actions" for b in blocks):
            log.warning("LEAVE_ALREADY_DECIDED requester=%s", requester)
            return

        verdict = "Approved" if approved else "Rejected"
        emoji = ":white_check_mark:" if approved else ":x:"

        client.chat_update(
            channel=body["channel"]["id"],
            ts=body["message"]["ts"],
            text=f"Leave request {verdict.lower()}",
            blocks=[
                blocks[0],
                {
                    "type": "context",
                    "elements": [
                        {
                            "type": "mrkdwn",
                            "text": f"{emoji} *{verdict}* by <@{manager}>",
                        }
                    ],
                },
            ],
        )

        client.chat_postMessage(
            channel=requester,
            text=f"Your leave request was {verdict.lower()} by <@{manager}>.",
        )

        log.info("LEAVE_DECISION_COMPLETED requester=%s verdict=%s", requester, verdict)

    except Exception:
        log.exception("LEAVE_DECISION_FAILED requester=%s", requester)
        raise


def approve(ack, body, client, respond, action):
    decide(ack, body, client, respond, action, True)


def reject(ack, body, client, respond, action):
    decide(ack, body, client, respond, action, False)


def register(app):
    app.action("leave_approve")(approve)
    app.action("leave_reject")(reject)