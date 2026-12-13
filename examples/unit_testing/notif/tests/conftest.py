from email.message import Message
from typing import ClassVar

import pytest
from fastapi.testclient import TestClient
from notif.config import FastConfig
from notif.emailing import AbstractEmailSender
from notif.views import fastapi


class Mailboxes:
    boxes: ClassVar[list[str]] = []


class FakeEmailSender(AbstractEmailSender):
    async def sendmail(self, addr: str, port: int, message: Message):
        Mailboxes.boxes.append(message.as_string())

    async def get_endpoint(self) -> tuple[str, int]:
        return "smtp", 25


@pytest.fixture()
def settings():
    return {
        "service_url_fmt": "http://{service}.{version}",
        "unversioned_service_url_fmt": "http://{service}",
        "email_sender": FakeEmailSender(),
    }


@pytest.fixture()
async def configure_dependency_injection(settings, async_blacksmith_client):
    await FastConfig.configure(settings)
    FastConfig.config.get_client = async_blacksmith_client


@pytest.fixture()
def client(configure_dependency_injection):
    client = TestClient(fastapi)
    yield client


@pytest.fixture()
def mboxes():
    Mailboxes.boxes.clear()
    yield Mailboxes.boxes
    Mailboxes.boxes.clear()
