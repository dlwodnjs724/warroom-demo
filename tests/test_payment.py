"""결제 서비스 단위 테스트.

⚠️ payment_method=None 케이스 테스트가 누락되어 NPE 가 production 까지 도달함.
"""

from unittest.mock import MagicMock

from app.services.payment import PaymentService


def test_process_payment_happy_path():
    service = PaymentService()
    service.gateway = MagicMock()
    service.gateway.charge.return_value = MagicMock(id="ch_abc123")

    user = MagicMock()
    user.payment_method = "pm_card_visa"

    result = service.process_payment(user, 10000)

    assert result["status"] == "ok"
    assert result["charge_id"] == "ch_abc123"
