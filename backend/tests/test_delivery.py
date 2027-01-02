from types import SimpleNamespace
from unittest.mock import patch

from app.academic import jobs
from app.core import mail
from app.operations import notices


def test_local_delivery_replay():
    assert jobs.app.conf.beat_schedule["operations"]["task"] == jobs.operations.name
    jobs.absences.apply(throw=True)
    jobs.operations.apply(throw=True)
    for tenant in notices.tenants():
        assert not notices.deliver(tenant)


def test_smtp_adapter_without_network():
    config = SimpleNamespace(
        demo_enabled=False,
        smtp_host="smtp.invalid",
        smtp_port=587,
        smtp_from="sender@example.invalid",
        smtp_user=None,
    )
    with (
        patch.object(mail, "get_settings", return_value=config),
        patch("smtplib.SMTP") as smtp,
    ):
        mail.deliver_reset("qa@example.invalid", "fixture")
        relay = smtp.return_value.__enter__.return_value
        relay.starttls.assert_called_once()
        relay.send_message.assert_called_once()
        assert relay.send_message.call_args.args[0]["To"] == "qa@example.invalid"
