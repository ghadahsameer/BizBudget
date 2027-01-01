from app.analytics import evaluate_forecast, mae_mape, naive
from tests.conftest import STRONG_PASSWORD, login, register, text


def save(client, **changes):
    data = {"name": "New Name", "email": "new@example.com",
            "new_password": "", "current_password": STRONG_PASSWORD}
    data.update(changes)
    return client.post("/account", data=data, follow_redirects=True)


def start(client):
    register(client)
    login(client)


def test_account_needs_login(client):
    assert client.get("/account").status_code == 302


def test_change_name_email_and_password(client):
    start(client)
    save(client, new_password="Another@456")
    client.get("/logout")
    login(client, email="new@example.com", password="Another@456")
    assert "new@example.com" in text(client.get("/account"))


def test_wrong_current_password_changes_nothing(client):
    start(client)
    save(client, current_password="Wrong@999")
    assert "user@example.com" in text(client.get("/account"))


def test_weak_password_and_taken_email_are_rejected(client):
    register(client, email="other@example.com")
    start(client)
    save(client, new_password="weak")
    save(client, email="other@example.com")
    assert "user@example.com" in text(client.get("/account"))


def test_naive_mae_and_mape():
    assert naive([1, 2, 5]) == 5
    mae, mape = mae_mape(naive, [100, 100, 100, 200, 100])
    assert mae == 100 and mape == 75


def test_evaluation_has_all_methods():
    result = evaluate_forecast([10, 20, 30, 40, 50])
    assert set(result) == {"naive", "moving_average", "linear_trend"}
