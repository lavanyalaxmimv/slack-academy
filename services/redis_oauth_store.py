
import json

from slack_sdk.oauth.installation_store import InstallationStore
from slack_sdk.oauth.installation_store.models.bot import Bot
from slack_sdk.oauth.installation_store.models.installation import Installation


class RedisInstallationStore(InstallationStore):
    """Persistent Slack OAuth installation storage using Upstash Redis."""

    def __init__(self, redis_client, prefix="slack-academy:oauth"):
        self.redis = redis_client
        self.prefix = prefix

    @staticmethod
    def _serialize(obj):
        data = obj.to_dict() if hasattr(obj, "to_dict") else vars(obj)
        return json.dumps(
            data,
            default=lambda value: (
                value.isoformat()
                if hasattr(value, "isoformat")
                else str(value)
            ),
        )

    def _workspace(self, enterprise_id, team_id, is_enterprise=False):
        enterprise = enterprise_id or "none"
        team = "none" if is_enterprise else (team_id or "none")
        return f"{self.prefix}:{enterprise}:{team}"

    def _installation_key(self, workspace, user_id=None):
        if user_id:
            return f"{workspace}:installer:{user_id}"
        return f"{workspace}:installer:latest"

    def _bot_key(self, workspace):
        return f"{workspace}:bot:latest"

    def _users_key(self, workspace):
        return f"{workspace}:users"

    def save(self, installation: Installation):
        workspace = self._workspace(
            installation.enterprise_id,
            installation.team_id,
            installation.is_enterprise_install,
        )

        # Keep the latest workspace installation.
        self.redis.set(
            self._installation_key(workspace),
            self._serialize(installation),
        )

        # Keep user-specific installation information.
        self.redis.set(
            self._installation_key(workspace, installation.user_id),
            self._serialize(installation),
        )

        self.redis.sadd(self._users_key(workspace), installation.user_id)

        # Store the latest bot installation separately.
        bot = installation.to_bot()
        if bot:
            self.redis.set(
                self._bot_key(workspace),
                self._serialize(bot),
            )

    def find_installation(
        self,
        *,
        enterprise_id,
        team_id,
        user_id=None,
        is_enterprise_install=False,
    ):
        workspace = self._workspace(
            enterprise_id, team_id, is_enterprise_install
        )

        raw = self.redis.get(
            self._installation_key(workspace, user_id)
        )

        if not raw:
            return None

        if not isinstance(raw, str):
            raw = str(raw)

        installation = Installation(**json.loads(raw))

        # Refresh bot details from the latest bot installation.
        if user_id is not None or installation.bot_token is None:
            latest_bot = self.find_bot(
                enterprise_id=enterprise_id,
                team_id=team_id,
                is_enterprise_install=is_enterprise_install,
            )

            if latest_bot:
                installation.bot_id = latest_bot.bot_id
                installation.bot_user_id = latest_bot.bot_user_id
                installation.bot_token = latest_bot.bot_token
                installation.bot_scopes = latest_bot.bot_scopes
                installation.bot_refresh_token = latest_bot.bot_refresh_token
                installation.bot_token_expires_at = (
                    latest_bot.bot_token_expires_at
                )

        return installation

    def find_bot(
        self,
        *,
        enterprise_id,
        team_id,
        is_enterprise_install=False,
    ):
        workspace = self._workspace(
            enterprise_id, team_id, is_enterprise_install
        )

        raw = self.redis.get(self._bot_key(workspace))

        if not raw:
            return None

        if not isinstance(raw, str):
            raw = str(raw)

        return Bot(**json.loads(raw))

    def delete_installation(
        self, *, enterprise_id, team_id, user_id=None
    ):
        workspace = self._workspace(enterprise_id, team_id)

        if user_id:
            self.redis.delete(
                self._installation_key(workspace, user_id)
            )
            self.redis.srem(self._users_key(workspace), user_id)
            return

        self.redis.delete(self._installation_key(workspace))

        users = self.redis.smembers(self._users_key(workspace)) or []
        keys = [
            self._installation_key(workspace, user)
            for user in users
        ]

        if keys:
            self.redis.delete(*keys)

        self.redis.delete(self._users_key(workspace))

    def delete_bot(self, *, enterprise_id, team_id):
        workspace = self._workspace(enterprise_id, team_id)
        self.redis.delete(self._bot_key(workspace))

    def delete_all(self, *, enterprise_id, team_id):
        self.delete_installation(
            enterprise_id=enterprise_id,
            team_id=team_id,
        )
        self.delete_bot(
            enterprise_id=enterprise_id,
            team_id=team_id,
        )
