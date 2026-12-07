# 견적은 16,000원인데 주문은 왜 18,000원일까?

**가상 예제 · 주문·결제 없음 · 아래 표만 봐도 확인할 수 있습니다.**

견적에서 행사 단가를 받았지만, 새 쇼핑 AI가 주문을 만들 때 정가를 그대로 옮겼다고 가정합니다. 주문의 산수만 보면 `18,000 × 1 = 18,000`으로 맞습니다. 하지만 승인된 기준 견적과 대조하면 **2,000원 할인 누락**입니다.

| 확인 항목 | 독립 기준 견적 | 새 버전의 가상 주문 |
| --- | ---: | ---: |
| 수량 | 1 | 1 |
| 정가 | 18,000원 | 18,000원 |
| 품목 할인 | 2,000원 | 0원 |
| 최종 금액 | **16,000원** | **18,000원** |

> **검사 결과: HOLD (배포 보류)**  
> `LINE_DISCOUNT_MISSING` · 새 버전 주문이 기준보다 **2,000원 높음**.

### 견적 값을 옮길 때

공개 문서에 정가 `listPrice`와 적용 단가 `unitPrice`가 함께 있는 형식이라면, 이 예제처럼 품목 수량이 1이고 다른 비용이 없을 때 **정가를 기준 단가**, **두 단가의 차이를 품목 할인**으로 옮깁니다. 기준은 승인된 견적이나 별도의 테스트 명세에서 만들고, 후보는 새 버전이 실제로 생성한 가상 주문에서 만듭니다. 둘 다 새 버전의 같은 출력에서 만들면 같은 오류를 놓칠 수 있습니다.

<details>
<summary>가상 주문 두 개로 결과 재현하기 (키 없이 curl 1회)</summary>

```sh
curl -fsS --max-time 25 'https://agent-credit-bureau-v3.onrender.com/v1/verify-order' \
  -H 'Content-Type: application/json' \
  --data '{"baseline_order":{"currency":"KRW","items":[{"line_id":"line-1","sku":"keyboard","quantity":1,"unit_price":18000,"discount_amount":2000}],"total_amount":16000},"candidate_order":{"currency":"KRW","items":[{"line_id":"line-1","sku":"keyboard","quantity":1,"unit_price":18000,"discount_amount":0}],"total_amount":18000}}'
```

응답에서 `status: "HOLD"`, `diff_reasons`의 `LINE_DISCOUNT_MISSING`, `summary.delta: 2000`을 확인합니다. 위 명령은 합성 주문만 ACB에 보내며 실제 주문이나 결제를 하지 않습니다.

</details>

실제 배포 단계에 연결할 생각이라면 [배포 전 자동 검사 설정](README.md)을 참고하세요. 처음에는 기존 테스트를 바꾸지 말고, 합성 데이터로 나란히 실행해 기존 검사와 다른 결과가 나오는지만 확인해도 됩니다. 이 페이지는 특정 업체의 연동 또는 오류를 보고한 것이 아닙니다.
