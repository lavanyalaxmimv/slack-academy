
import os

from dotenv import load_dotenv

load_dotenv()

# Existing Slack credentials (retained for existing lab functionality)
SLACK_BOT_TOKEN = os.getenv("SLACK_BOT_TOKEN")
SLACK_APP_TOKEN = os.getenv("SLACK_APP_TOKEN")

# Slack OAuth credentials
SLACK_CLIENT_ID = os.environ["SLACK_CLIENT_ID"]
SLACK_CLIENT_SECRET = os.environ["SLACK_CLIENT_SECRET"]
SLACK_SIGNING_SECRET = os.environ["SLACK_SIGNING_SECRET"]

# Existing application configuration
NEW_MANAGERS_CHANNEL_ID = os.environ["NEW_MANAGERS_CHANNEL_ID"]
APPROVALS_CHANNEL_NAME = os.environ["APPROVALS_CHANNEL_NAME"]


def _parse_manager_ids(env_name: str) -> set[str]:
    return {
        manager_id.strip()
        for manager_id in os.getenv(env_name, "").split(",")
        if manager_id.strip()
    }


MANAGER_IDS_BY_TEAM = {
    "T0CJ2D7TX41": _parse_manager_ids("MANAGER_IDS_T0CJ2D7TX41"),
    "T0CET8A7MMF": _parse_manager_ids("MANAGER_IDS_T0CET8A7MMF"),
}
