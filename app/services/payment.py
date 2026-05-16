"""결제 처리 서비스.

장애 시나리오:
- 사용자가 payment_method 등록 없이 결제 시도 (user.payment_method = None)
- StripeGateway.charge() 가 self.client.charges.create(...) 호출
- self.client 이 lazy init 상태 (None) → AttributeError: 'NoneType' has no attribute 'charges'
"""

from app.gateways.stripe import StripeGateway


class PaymentService:
    def __init__(self):
        self.gateway = StripeGateway()

    def process_payment(self, user, amount):
        self._validate_amount(amount)
        result = self.gateway.charge(user.payment_method, amount)
        return {"status": "ok", "charge_id": result.id}

    def _validate_amount(self, amount):
        if amount <= 0:
            raise ValueError(f"invalid amount: {amount}")
