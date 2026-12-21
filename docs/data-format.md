# 데이터 형식

모든 JSONL은 UTF-8이다. 한 줄에 JSON 객체 하나를 쓴다.
`data`에는 실제 집필 자료, `tests\examples`에는 조판 시험 자료만 둔다.

## 항목

다음은 형식 설명이다. 꺾쇠 부분을 실제 값으로 바꾸고 JSONL 한 줄로 저장한다.

```json
{
  "id": "CS-000001",
  "module": "CS",
  "headword": "<확인한 표제어>",
  "foreign": "<확인한 원어명>",
  "text": "<직접 집필한 본문>\n\n<다음 문단>",
  "aliases": ["<다른 표기>"],
  "related_ids": [],
  "source_ids": ["SRC-001"],
  "review_status": "draft",
  "preserve_paragraphs": true
}
```

| 필드 | 규칙 |
|---|---|
| `id` | 프로젝트 전체에서 유일하고 갱신 때 유지되는 문자열 |
| `module` | 설정에 정의한 모듈 ID |
| `headword`, `text` | 비어 있지 않은 문자열 |
| `aliases` | 다른 이름의 목록. 없으면 빈 목록 |
| `related_ids` | 같은 정본에 실제로 존재하는 관련 항목 ID 목록. 현재는 편집 검증용이며 자동으로 본문에 인쇄하지 않음 |
| `source_ids` | 출처 목록에 존재하는 ID 한 개 이상 |
| `review_status` | `draft` 또는 실제 승인 뒤의 `approved` |
| `foreign`, `reading` | 선택. 원어명과 독음 |
| `sort_key` | 선택. 별도 정렬 키 |
| `preserve_paragraphs` | 선택. `true`이면 문단 경계를 유지 |
| `sample` | 선택. `true`인 조판 견본은 출판 금지 |

ID는 모듈을 옮겨도 바꾸지 않는다. 같은 모듈에서 같은 표제어가 나오면 자동 병합하지 않고 오류로 알린다.
`sort_key`의 정렬, 공백만 다른 별칭 생략과 언어별 색인 탭은 기존 엔진을 따른다.

## 출처

```json
{
  "id": "SRC-001",
  "kind": "dump",
  "title": "<문서 제목>",
  "publisher": "Wikipedia contributors",
  "checked_at": "2026-12-12",
  "locator": "<실제로 읽은 덤프 파일과 문서 위치>",
  "snapshot": "<스냅숏 날짜 또는 판본>",
  "article": "<언어판과 문서 제목 또는 revision URL>",
  "license": "<확인한 라이선스와 URL>",
  "rights_verified": false
}
```

`kind`는 `dump`, `enterprise`, `external`, `original` 중 하나다.
`enterprise`와 `external`의 `locator`에는 실제 HTTP(S) URL이 필요하다.
`dump`에는 `snapshot`과 `article`이 필요하다.
`original`은 프로젝트가 직접 만든 자료에만 쓴다. 외부 자료를 바탕으로 집필했다고 해서 출처를 `original`로 바꾸지 않는다.

`rights_verified=true`는 사람이 이용 조건을 확인했다는 기록이다. 프로그램이 권리를 판단했다는 뜻이 아니다.
문장별 근거, 판본 충돌과 편집 판단은 `sources\private`의 편집 기록에 보관한다. 근거 기록(`*.evidence.jsonl`), 위키백과 덤프 발췌(`research-en`, `research-ko`)와 검토 그림은 `7z\evidence.7z`로 공유한다. 저작권 서적(`reference`)과 대조문은 공유하지 않는다.
공개 출처표에는 보호 원문을 넣지 않는다.

## 비공개 문구 대조 자료

출판 검사에는 `sources\private\comparisons.jsonl`을 사용한다.
다른 경로는 `--comparisons`로 지정할 수 있으나 프로젝트 내부에 있어야 한다.

```json
{"entry_id":"CS-000001","source_id":"SRC-001","language":"ko","text":"<같은 대상의 출처 본문 또는 한국어 직역문>"}
```

비원저작 출처마다 `(entry_id, source_id, language)` 조합을 하나씩 둔다.
`language`는 해당 모듈의 집필 언어다. 원전 언어가 다르면 집필 언어로 직역한 대조문을 둔다.
대조문이 없거나 문구 검사에 탈락하면 출판하지 않는다.
직역문의 정확성과 원전의 동일 대상 여부는 사람이 별도로 확인한다.

이 파일은 Git과 배포 대상에서 제외한다. 출판 보고서에는 내용이 아니라 해시만 기록한다.
API 키는 JSONL이나 설정 파일에 쓰지 않는다.
