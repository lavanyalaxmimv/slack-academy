from services import config


def is_manager(team_id: str, user_id: str) -> bool:
    managers = config.MANAGER_IDS_BY_TEAM.get(team_id, set())
    return user_id in managers


def request_blocks(requester: str, details: str) -> list[dict]:
    return [
        {
            "type": "section",
            "text": {"type": "mrkdwn", "text": f"*Leave request* from <@{requester}>\n{details}"},
        },
        {
            "type": "actions",
            "elements": [
                {
                    "type": "button",
                    "text": {"type": "plain_text", "text": "Approve"},
                    "style": "primary",
                    "action_id": "leave_approve",
                    "value": requester,
                },
                {
                    "type": "button",
                    "text": {"type": "plain_text", "text": "Reject"},
                    "style": "danger",
                    "action_id": "leave_reject",
                    "value": requester,
                },
            ],
        },
    ]