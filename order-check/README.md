# 주문 검증을 배포 전에 한 줄로 실행하기

[check_order.py](check_order.py)를 저장한 뒤 Python 3.10 이상에서 실행하세요. 설치, 회원가입, API 키가 필요 없습니다.

```sh
python check_order.py --sample hold
```

이 가상 주문은 결제 합계가 양쪽 모두 16,000원이지만 후보 주문의 키보드 배열 옵션이 빠져 있습니다. `HOLD: OPTION_MISSING`이면 정상입니다. `--sample pass`로 같은 주문 두 개를 비교하면 `PASS`가 나옵니다.

## GitHub Actions로 한 번만 연결하기

기존 배포 워크플로에서 새 버전의 가상 주문 JSON을 만드는 단계 뒤, **실제 배포 단계 앞**에 이 설정을 붙여 넣고 두 파일 경로만 프로젝트에 맞게 바꾸세요. Linux 실행 환경에 Python 3.10 이상과 HTTPS 외부 연결이 필요합니다. ACB 가입, 카드, 비밀키는 사용하지 않습니다.

```yaml
      # Place this after generating the synthetic candidate JSON, before your deploy step.
      - name: Check the candidate order
        uses: saka20130026-oss/agent-verification-api-quickstart/order-check/action@707eac292e3497fdd17e4f35bb7db0faa8b91977
        with:
          baseline: tests/orders/expected.json
          candidate: build/test-orders/candidate.json
```

- `baseline`: 주문 명세나 이전 정상 버전에서 만든 독립 기준. 새 버전이 매번 이 기준 파일을 덮어쓰면 안 됩니다.
- `candidate`: 현재 배포하려는 버전이 CI에서 실제로 만든 가상 주문. 고정 예제만 반복 검증하면 회귀를 잡을 수 없습니다.
- 배포가 같은 작업의 다음 단계라면 실패를 무시하지 마세요. 별도 작업이라면 배포 작업이 검사 작업에 `needs`로 연결돼야 합니다. 배포에 `always()` 또는 `continue-on-error`를 사용하지 마세요.
- GitHub 실행 요약에 PASS, HOLD의 차이 코드, 또는 UNVERIFIED만 남습니다. 입력 주문은 요약에 쓰지 않지만 비교를 위해 공개 ACB API로 전송합니다. **고객·결제 정보 없는 합성 데이터 또는 외부 전송이 승인된 비식별 테스트 데이터만** 쓰세요. 지원 형식은 아래 예제처럼 테스트용 ID와 문자열 옵션을 쓰는 KRW 주문입니다.
- 코딩 AI에 점검 방법을 알려주려면 [주문 검증 스킬](../skills/acb-order-release-check/SKILL.md)을 프로젝트에 복사할 수 있습니다. 스킬은 안내이고 실제 배포 중단은 위 CI 연결이 담당합니다.

[처음부터 실행하는 예제 워크플로](example-workflow.yml) · [가상 배포 검증 결과](https://github.com/saka20130026-oss/agent-verification-api-quickstart/actions/runs/47755404214)

## 터미널에서 직접 검사하기

기준 주문은 기존 정상 버전이나 별도의 테스트 명세에서 만들고, 후보 주문은 새 버전에서 생성하세요. **같은 출력에서 기준과 후보를 만들면 같은 오류를 놓칠 수 있습니다.**

```sh
python check_order.py --baseline expected.json --candidate candidate.json
```

이 명령을 CI의 배포 단계 앞에 두세요. **종료 코드 0일 때만 다음 단계로 진행**하고, 실패를 무시하는 설정은 사용하지 마세요.

| 종료 코드 | 의미 |
| --- | --- |
| 0 | PASS: 기준과 일치 |
| 1 | HOLD: 값이나 필드가 달라 배포 보류 |
| 2 | UNVERIFIED: 연결 실패, 입력 오류 또는 예상 밖 응답. 배포 보류 |

주문 형식은 [기준 예제](expected.json)와 [옵션이 빠진 후보 예제](candidate.json)를 참고하세요. 금액은 원화 정수입니다. 이 스크립트는 주문 JSON 두 개를 공개 ACB API에 보냅니다. **가상 데이터나 비식별화한 테스트 데이터만 사용**하고, 이름·주소·연락처·결제 정보·비밀키가 담긴 실주문은 보내지 마세요. 주문·결제를 실행하지 않으며 PASS는 거래 승인이 아닙니다.

MCP로 연결하려면 [ACB Order Check 독립 패키지](https://github.com/saka20130026-oss/agent-verification-api-quickstart/releases/tag/acb-order-check-v0.1.0)를 사용하세요.
