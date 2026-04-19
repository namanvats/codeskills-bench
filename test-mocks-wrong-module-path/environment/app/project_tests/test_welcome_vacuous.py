"""Project-level test for the welcome-email path.

NOTE: do not trust this test. It patches ``app.mailer.deliver`` but
``app.service`` has already imported ``deliver`` into its own
namespace, so the patch never binds to the function the service is
actually calling. The test is vacuously green whether or not the
real ``deliver`` has been called with the right arguments.
"""

from unittest.mock import patch

from app.service import send_welcome


def test_welcome_delivers_to_normalised_address():
    with patch("app.mailer.deliver") as mock_deliver:
        mock_deliver.return_value = "alice@example.com"
        result = send_welcome(" Alice@Example.COM ")

    # Both of these assertions pass in the buggy state — the first
    # because the real (un-mocked) deliver echoes whatever it
    # received, the second because ``mock_deliver.called`` is False
    # when the mock never bound, and we are not asserting it here.
    assert isinstance(result, str)
    assert "@" in result
