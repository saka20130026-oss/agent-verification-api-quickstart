# 주문 검증을 배포 전에 한 줄로 실행하기

[check_order.py](check_order.py)를 저장한 뒤 Python 3.10 이상에서 실행하세요. 설치, 회원가입, API 키가 필요 없습니다.

```sh
python check_order.py --sample hold
```

이 가상 주문은 결제 합계가 양쪽 모두 16,000원이지만 후보 주문의 키보드 배열 옵션이 빠져 있습니다. `HOLD: OPTION_MISSING`이면 정상입니다. `--sample pass`로 같은 주문 두 개를 비교하면 `PASS`가 나옵니다.

## 내 배포 검사에 연결하기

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
