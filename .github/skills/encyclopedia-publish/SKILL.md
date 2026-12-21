---
name: encyclopedia-publish
description: "검토용 PDF, 출처표, 출판 승인 양식과 승인된 공개판을 만들 때 사용한다."
---

# 출판

1. `AGENTS.md`, `docs\publishing.md`, `docs\editorial-rules.md`를 읽는다.
2. 실제 항목과 출처를 검사하고 초안 PDF를 만든다. 견본으로 출판 승인을 만들지 않는다.
3. 사실·동일 대상·표기·수식·그림·권리를 검토한다. 비원저작 출처마다 같은 항목의 같은 언어 대조문을 확보한다.
4. `review_status`와 `rights_verified`는 실제 검토와 승인에 맞게 기록한다. 공개 본문 라이선스는 실제 출처 조건에 맞춰 정한다.
5. `validate --publish`를 통과시킨다. 자동 검사는 사실이나 법적 적합성을 확정하지 않는다.
6. `prepare-review`로 승인하지 않은 양식을 만든다. 검토자가 항목들을 확인하고 승인할 때까지 `ready_for_publication=false`를 유지한다.
7. 승인 후 `render --publish`를 실행한다. 입력이나 자산이 바뀌어 검토가 낡았으면 우회하지 않는다.
8. 생성된 언어별 PDF(`-ko-`, `-en-`)마다 `CREDITS.tsv`, 보고서의 해시·쪽 수·출처를 대조한다. 두 판의 항목 수가 같은지도 확인한다. 기록에 없는 외부 업로드는 하지 않는다.
9. 실제 원고의 전 언어판 출력 직후 `post-update-clean`이 자동 실행된다. 해당 스킬에 따라 마지막 렌더링 기록과 Git 제외 상태를 확인한다. 압축이나 정리를 위해 렌더링을 반복하지 않는다.

공개판 생성과 공개 배포는 별도 작업이다. `release\pub`을 만들었다고 업로드하거나 Git에 추가하지 않는다.
