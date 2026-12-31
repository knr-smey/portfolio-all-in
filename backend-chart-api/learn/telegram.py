"""
telegram.py - Sends messages to one PRIVATE channel.

A message can be: sent, refused (safe to try again), or unknown (the connection broke while
waiting for the answer, so it may have arrived). Unknown messages are never sent again.
"""
import logging
import time

import requests
from urllib3.exceptions import NewConnectionError

log = logging.getLogger("learn.telegram")


class Refused(Exception):
    """Telegram did not take the message. Trying again is safe."""


class Unknown(Exception):
    """The message may or may not have arrived."""


class Telegram:
    def __init__(self, token: str, chat_id: str, wait=time.sleep, topic_id: str = ""):
        self._url, self._token, self._chat, self._wait = f"https://api.telegram.org/bot{token}/", token, chat_id, wait
        self._topic = {"message_thread_id": topic_id} if topic_id else {}     # a topic of a group

    def _hide(self, error: object) -> str:
        # Errors from requests contain the address, and the address contains the token
        return str(error).replace(self._token, "<token>")

    def _call(self, method: str, data: dict) -> dict:
        try:
            res = requests.post(self._url + method, data=data, timeout=15)
        except requests.RequestException as exc:
            never_left = isinstance(exc, requests.ConnectTimeout) or isinstance(
                getattr(exc.args[0] if exc.args else None, "reason", None), NewConnectionError)
            raise (Refused if never_left else Unknown)(self._hide(exc)) from None
        try:
            answer = res.json()
        except ValueError:
            raise Unknown(f"Telegram answered {res.status_code} without details") from None
        if not answer.get("ok"):
            error = Refused(f"Telegram error {res.status_code}: {self._hide(answer.get('description'))}")
            error.wait = answer.get("parameters", {}).get("retry_after")
            raise error
        return answer["result"]

    def check_private(self) -> None:
        """Fails when the channel is public. A public channel has a @username, a private one has not."""
        chat = self._call("getChat", {"chat_id": self._chat})
        if chat.get("username"):
            raise RuntimeError("this channel is PUBLIC (it has a @username). Trade Learn only posts to a private channel.")
        log.info("Telegram is ready: private %s \"%s\"", chat.get("type"), chat.get("title") or "chat")

    def channels(self) -> dict[int, str]:
        """Channels where somebody posted since the bot was added (Telegram remembers 24 hours)."""
        posts = [u["channel_post"]["chat"] for u in self._call("getUpdates", {}) if "channel_post" in u]
        return {chat["id"]: chat.get("title", "") + (" (PUBLIC)" if chat.get("username") else " (private)") for chat in posts}

    def send(self, text: str, tries: int = 3) -> None:
        for attempt in range(1, tries + 1):
            try:
                self._call("sendMessage", {"chat_id": self._chat, "text": text, **self._topic})
                return
            except Refused as exc:
                if attempt == tries:
                    raise
                pause = min(getattr(exc, "wait", None) or 2 ** attempt, 60)
                log.warning("%s. Trying again in %s seconds", exc, pause)
                self._wait(pause)
