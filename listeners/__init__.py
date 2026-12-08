
from listeners import assistant, events

from . import actions, commands, discount, home, orderflow, orderstatus, shortcuts, accounts,events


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