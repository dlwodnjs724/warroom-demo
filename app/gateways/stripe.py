"""Stripe 결제 게이트웨이.

커밋 abc1234 에서 lazy initialization 패턴으로 변경되었으나
charge() 메서드에서 _ensure_client() 호출이 누락된 상태.
payment_method=None 케이스에서 NullPointerException 유발.
"""

import stripe

from app import settings


class StripeGateway:
    def __init__(self):
        self.client = None  # lazy init

    def _ensure_client(self):
        if self.client is None:
            self.client = stripe.Client(api_key=settings.STRIPE_KEY)

    def refund(self, charge_id):
        self._ensure_client()
        return self.client.refunds.create(charge=charge_id)

    def charge(self, payment_method, amount):
        self._ensure_client()
        params = {
            "amount": amount,
            "currency": "krw",
            "payment_method": payment_method,
        }
        return self.client.charges.create(**params)
