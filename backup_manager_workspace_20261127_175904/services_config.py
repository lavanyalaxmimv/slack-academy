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
MANAGER_IDS = {m.strip() for m in os.environ["MANAGER_IDS"].split(",") if m.strip()}
APPROVALS_CHANNEL_NAME = os.environ["APPROVALS_CHANNEL_NAME"]
