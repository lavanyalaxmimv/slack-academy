from unittest.mock import Mock

from listeners import events


def test_app_mention_greeting():
    say = Mock()
    event = {
        "text": "hello",
        "user": "U_USER1",
        "ts": "123.456",
    }

    events.handle_app_mention(event, say, Mock())

    say.assert_called_once()
    assert "U_USER1" in say.call_args.kwargs["text"]
    assert "online" in say.call_args.kwargs["text"]


def test_app_mention_without_user():
    say = Mock()
    event = {"text": "hello", "ts": "123.456"}

    events.handle_app_mention(event, say, Mock())

    say.assert_called_once()
    assert "there" in say.call_args.kwargs["text"]


def test_summarize_mention_redirects_to_assistant():
    say = Mock()
    event = {
        "text": "please summarize this",
        "ts": "123.456",
        "channel": "C_TEST",
    }

    events.handle_app_mention(event, say, Mock())

    say.assert_called_once()
    assert "Assistant" in say.call_args.kwargs["text"]
    assert say.call_args.kwargs["thread_ts"] == "123.456"


def test_app_mention_replies_in_existing_thread():
    say = Mock()
    event = {
        "text": "hello",
        "user": "U_USER1",
        "ts": "123.456",
        "thread_ts": "111.222",
    }

    events.handle_app_mention(event, say, Mock())

    assert say.call_args.kwargs["thread_ts"] == "111.222"
