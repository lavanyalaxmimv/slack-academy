
import os

from flask import Flask, jsonify, request
from slack_bolt import App as SlackApp
from slack_bolt.adapter.flask import SlackRequestHandler
from slack_bolt.oauth.oauth_settings import OAuthSettings
from slack_sdk.oauth.installation_store import FileInstallationStore
from slack_sdk.oauth.state_store import StatelessOAuthStateStore

from listeners import register_listeners
from services import config
from services.discounts import configure_redis

# Vercel requires persistent installation storage.
if os.getenv("VERCEL") or os.getenv("VERCEL_ENV"):
    if not (
        os.getenv("UPSTASH_REDIS_REST_URL")
        and os.getenv("UPSTASH_REDIS_REST_TOKEN")
    ):
        raise RuntimeError("Upstash Redis environment variables are missing")

    from upstash_redis import Redis

    from services.redis_oauth_store import RedisInstallationStore

    redis_client = Redis.from_env()
    installation_store = RedisInstallationStore(redis_client)

    # Use the same Upstash Redis connection for discount persistence.
    configure_redis(redis_client)

else:
    # Preserve existing local development storage.
    installation_store = FileInstallationStore(
        base_dir="data/installations",
        client_id=config.SLACK_CLIENT_ID,
    )


# Stateless OAuth state expires after 10 minutes.
state_store = StatelessOAuthStateStore(
    expiration_seconds=600,
    signing_secret=config.SLACK_SIGNING_SECRET,
)


oauth_settings = OAuthSettings(
    client_id=config.SLACK_CLIENT_ID,
    client_secret=config.SLACK_CLIENT_SECRET,
    scopes=[
        "commands",
        "app_mentions:read",
        "assistant:write",
        "chat:write",
        "channels:history",
        "groups:history",
        "im:history",
        "mpim:history",
    ],
    installation_store=installation_store,
    state_store=state_store,
)


# Slack Bolt application.
bolt_app = SlackApp(
    signing_secret=config.SLACK_SIGNING_SECRET,
    oauth_settings=oauth_settings,
    process_before_response=True,
)

register_listeners(bolt_app)


# Flask application exported for Vercel.
app = Flask(__name__)
handler = SlackRequestHandler(bolt_app)


@app.route("/", methods=["GET"])
def health():
    return jsonify({
        "status": "ok",
        "service": "Slack Academy",
    })


@app.route("/slack/events", methods=["POST"])
def slack_events():
    return handler.handle(request)


@app.route("/slack/install", methods=["GET"])
def slack_install():
    return handler.handle(request)


@app.route("/slack/oauth_redirect", methods=["GET"])
def slack_oauth_redirect():
    return handler.handle(request)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=3000)
