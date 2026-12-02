# 이 저장소에서 일할 때 (사용자 요청)

- 사용량 한도에 걸려 작업이 멈출 수 있는 긴 작업이면, 사용량이 다시 채워졌을 때 자동으로 이어지게 한다.
  작업을 시작할 때 이 세션으로 들어오는 1시간마다의 예약 작업('작업 자동 이어하기')을 만들고(create_trigger),
  작업이 다 끝나면 그 예약 작업을 끈다(update_trigger enabled=false). (2025-10-23, 2026-11-27에 같은 요청)
- 사복음서와 잠언 앱의 작업 기록과 빌드 방법은 docs/PLAN-gospels.md에 있다.
- 12/02부터 이 앱은 네이버로 만든 Claude 계정에서 고치고, 고친 것은 이 계정의 아티팩트 https://claude.ai/artifact/6AVg2PEX8uMQUbf3xUh4Xk 에 올린다.
  계정과 아티팩트 이야기(Ap1Sb, 3joQ와의 관계)는 docs/PLAN-gospels.md의 ‘계정과 아티팩트’에 있다.
