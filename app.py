
from flask import Flask, request
from slack_bolt import App
from slack_bolt.adapter.flask import SlackRequestHandler
from slack_bolt.oauth.oauth_settings import OAuthSettings
from slack_sdk.oauth.installation_store import FileInstallationStore
from slack_sdk.oauth.state_store import FileOAuthStateStore

from listeners import register_listeners
from services import config


# Store each workspace installation separately
installation_store = FileInstallationStore(
    base_dir="data/installations",
    client_id=config.SLACK_CLIENT_ID,
)

# Store temporary OAuth state for validation
state_store = FileOAuthStateStore(
    expiration_seconds=600,
    base_dir="data/oauth_states",
    client_id=config.SLACK_CLIENT_ID,
)

# Slack OAuth configuration
oauth_settings = OAuthSettings(
    client_id=config.SLACK_CLIENT_ID,
    client_secret=config.SLACK_CLIENT_SECRET,
    
    scopes=[
        "commands",
        "reactions:read",
        "app_mentions:read",
        "channels:history",
        "channels:join",
        "channels:read",
        "channels:manage",
        "chat:write",
        "chat:write.public",
        "files:write",
        "groups:history",
        "groups:read",
        "users:read",
        "im:history",
        "incoming-webhook",
        "assistant:write",
        "mpim:read",
    ],

    installation_store=installation_store,
    state_store=state_store,
)

# Initialize Slack Bolt in HTTP/OAuth mode
app = App(
    signing_secret=config.SLACK_SIGNING_SECRET,
    oauth_settings=oauth_settings,
)

# Keep all existing Slack listeners
register_listeners(app)

# Flask HTTP server
flask_app = Flask(__name__)
handler = SlackRequestHandler(app)


@flask_app.route("/slack/events", methods=["POST"])
def slack_events():
    return handler.handle(request)


@flask_app.route("/slack/install", methods=["GET"])
def slack_install():
    return handler.handle(request)


@flask_app.route("/slack/oauth_redirect", methods=["GET"])
def slack_oauth_redirect():
    return handler.handle(request)


if __name__ == "__main__":
    flask_app.run(host="0.0.0.0", port=3000)
