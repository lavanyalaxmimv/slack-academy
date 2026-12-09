from listeners import assistant

from . import (
    accounts,
    actions,
    commands,
    discount,
    events,
    home,
    orderflow,
    orderstatus,
    shortcuts,
)


def register_listeners(app):
    commands.register(app)
    actions.register(app)
    shortcuts.register(app)
    discount.register(app)
    home.register(app)
    orderflow.register(app)
    accounts.register(app)
    orderstatus.register(app)
    events.register(app)
    app.use(assistant.assistant)
