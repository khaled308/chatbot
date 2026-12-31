import pytest

from core.config import settings


def signup(client, email):
    return client.post(
        "/auth/register",
        json={"name": "Someone", "email": email, "password": "password123"},
    )


def test_registration_is_open_when_no_allowlist(client, monkeypatch):
    monkeypatch.setattr(settings, "registration_allowed_emails", "")

    response = signup(client, "anyone@example.com")

    assert response.status_code == 201


def test_registration_rejects_an_email_outside_the_allowlist(client, monkeypatch):
    monkeypatch.setattr(
        settings, "registration_allowed_emails", "khaledgaballa4@gmail.com"
    )

    response = signup(client, "stranger@example.com")

    assert response.status_code == 403
    assert response.json()["error"]["message"] == (
        "Registration is limited to invited emails"
    )


def test_registration_allows_a_listed_email(client, monkeypatch):
    monkeypatch.setattr(
        settings,
        "registration_allowed_emails",
        "khaledgaballa4@gmail.com, Second@Example.com",
    )

    assert signup(client, "khaledgaballa4@gmail.com").status_code == 201
    assert signup(client, "second@example.com").status_code == 201
