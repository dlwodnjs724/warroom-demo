# Incident fake-thread-test-1779346641

- **Severity**: HIGH
- **Created**: 2026-05-21T06:57:31.355053

## Triage Summary

- 심각도: HIGH
- 카테고리: code
- 영향 서비스: payment-service
- 영향 사용자: 약 312명
- 최초 발생: 2026-04-09 03:10 UTC
- MTTD 추정: 약 2분 (03:12 UTC 알람 감지)
- 트리거 후보: 03:10 UTC 배포 (커밋 abc1234, Stripe 클라이언트 초기화 로직 변경)
- 요약: FAKE: thread reply 검증용 오류가 결제 서비스에서 배포 직후부터 급증. 최근 1시간 내 847회 발생. lazy initialization 변경이 트리거로 추정됨.
- Sentry 이슈 ID: fake-thread-test-1779346641

## Root Cause

## 근본 원인 분석

### 5 Whys
1. **왜** NullPointerException이 발생했는가?
   → self.client가 None인 상태에서 charges.create()가 호출됨 [Confirmed]
2. **왜** self.client가 None이었는가?
   → charge() 메서드에서 _ensure_client() 호출이 누락됨 [Confirmed]
3. **왜** _ensure_client() 호출이 누락되었는가?
   → 커밋 abc1234에서 lazy init 패턴 도입 시 charge()를 수정하지 않음 [Confirmed]
4. **왜** 코드 리뷰에서 이를 발견하지 못했는가?
   → lazy init 적용 범위 체크리스트 부재 [Estimated]
5. **왜** 테스트가 이를 잡지 못했는가?
   → payment_method=None 케이스에 대한 단위 테스트 미존재 [Confirmed]

### Fishbone 분류
- **Technology**: charge()에서 _ensure_client() 미호출, 자동 None 검사 부재
- **Process**: lazy init 패턴 도입 시 영향 범위 체크리스트 없음, 코드 리뷰 누락
- **People**: 패턴 변경 시 호출부 전체 검토 관행 부재
- **Environment**: 배포 직후 트래픽이 몰리는 시간대와 겹침

### 직접 원인
charge() 메서드 내 _ensure_client() 호출 누락 [Confirmed]

### 근본 원인
lazy init 패턴 도입 시 영향받는 모든 호출부를 검토하는 프로세스 부재 [Estimated]

### 기여 요인
- payment_method=None 케이스 단위 테스트 부재 [Confirmed]
- 배포 후 결제 에러율 알람 임계값이 높아 MTTD 지연 [Estimated]

## Patch Suggestion

```diff
--- a/app/gateways/stripe.py
+++ b/app/gateways/stripe.py
@@ -22,6 +22,7 @@ class StripeGateway:
         return self.client.refunds.create(charge=charge_id)

     def charge(self, payment_method, amount):
+        self._ensure_client()
         params = {
             "amount": amount,
             "currency": "krw",
```

## Post-Mortem Draft

## 포스트모템

### 단기 액션 (즉시~1주) — Prevention / Detection
| ID | 액션 | Defense Layer | KPI |
|----|------|--------------|-----|
| REM-001 | charge()에 _ensure_client() 추가 후 즉시 배포 | Prevention | 에러율 0으로 복귀 |
| REM-002 | payment_method=None 단위 테스트 추가 | Prevention | 테스트 통과율 100% |
| REM-003 | 결제 에러율 알람 임계값 0.5% → 0.1%로 강화 | Detection | MTTD < 1분 |

### 중기 액션 (1~4주) — Prevention / Response
| ID | 액션 | Defense Layer | KPI |
|----|------|--------------|-----|
| REM-004 | lazy init 패턴 도입 시 호출부 전체 검토 체크리스트 PR 템플릿에 추가 | Prevention | 체크리스트 적용률 100% |
| REM-005 | 결제 서비스 카나리 배포 도입 | Response | 카나리 배포 적용률 100% |

### 장기 액션 (1~3개월) — Recovery
| ID | 액션 | Defense Layer | KPI |
|----|------|--------------|-----|
| REM-006 | 결제 게이트웨이 자동 롤백 구현 | Recovery | MTTR < 5분 |
| REM-007 | lazy init 패턴 린터 룰 추가 | Prevention | 린터 경고 0건 |
