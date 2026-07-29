from unittest.mock import MagicMock, patch

from app.services.mailer import send_email


def test_send_email_success():
    with patch("app.services.mailer.smtplib.SMTP") as mock_smtp:
        mock_server = MagicMock()
        mock_smtp.return_value.__enter__.return_value = mock_server

        sent, error = send_email("student@example.com", "Subject", "Body")

        assert sent is True
        assert error is None
        mock_server.send_message.assert_called_once()


def test_send_email_connection_refused_fails_gracefully():
    with patch("app.services.mailer.smtplib.SMTP", side_effect=ConnectionRefusedError("refused")):
        sent, error = send_email("student@example.com", "Subject", "Body")

    assert sent is False
    assert "refused" in error


def test_send_email_smtp_exception_fails_gracefully():
    import smtplib

    with patch(
        "app.services.mailer.smtplib.SMTP",
        side_effect=smtplib.SMTPConnectError(421, "cannot connect"),
    ):
        sent, error = send_email("student@example.com", "Subject", "Body")

    assert sent is False
    assert error is not None
