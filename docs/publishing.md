# 초안과 공개판 만들기

프로젝트 루트에서 `$env:PYTHONUTF8='1'`을 설정한 뒤 실행한다.
`uv sync --locked`는 처음 환경을 만들거나 잠금 파일이 바뀌었을 때 사용한다.

## 1. 초안

```powershell
uv run --locked python scripts\encyclopedia.py validate
uv run --locked python scripts\encyclopedia.py render --date 2026-12-12
```

실제 입력이 아직 비어 있으면 위 명령은 실패한다. 조판만 확인할 때는 각각 `--sample`을 붙인다.
결과는 `release`에 저장한다. 미승인 상태는 표지 지면 대신 PDF 메타데이터에 기록한다. 승인한 공개판은 `release\pub`에 따로 만든다.
`--records`, `--sources`, `--config`로 다른 프로젝트 내부 입력을 지정할 수 있다.
명령은 다른 작업 폴더에서 스크립트의 절대 경로로 실행해도 프로젝트 기준으로 입력을 찾는다.

## 2. 출판 전 확인

모든 항목에 대해 문장 근거와 동일 대상, 표기, 수식, 참조, 문구 중복, 출처 권리를 확인한다.
승인된 항목만 `review_status="approved"`로 바꾼다.
실제 출처 조건에 맞게 출처의 `rights_verified`와 설정의 `book.text_license`를 기록한다.
원전별 같은 언어 대조문은 [데이터 형식](data-format.md)에 맞춰 비공개로 준비한다.

```powershell
uv run --locked python scripts\encyclopedia.py validate --publish
uv run --locked python scripts\encyclopedia.py render --date 2026-12-12
uv run --locked python scripts\encyclopedia.py prepare-review
```

마지막 명령은 `data\publication-review.json`에 **미승인 양식**만 만든다.
기존 검토가 있으면 덮어쓰지 않는다. 재검토가 필요하면 이전 양식을 보존하고 새로 만든다.
양식은 입력, 설정, 렌더링 코드, 실행 스크립트, 잠금 파일, 글꼴과 그림의 SHA-256을 기록한다.

검토자는 최종 초안의 실제 PDF와 텍스트를 확인한 뒤 다음을 기록한다.

- `reviewer`: 실제 검토자.
- `reviewed_at`: 실제 검토일, `YYYY-MM-DD`.
- `checks`: 각 검사를 마쳤을 때만 `true`.
- `pending_checks`: 남은 검사가 없을 때만 빈 목록.
- `ready_for_publication`: 실제 출판 승인을 받았을 때만 `true`.

에이전트가 테스트 통과만으로 검토자나 사용자 승인을 만들어서는 안 된다.
입력·코드·글꼴·그림이 달라지면 해시가 맞지 않아 출판이 차단된다.

## 3. 공개판

```powershell
uv run --locked python scripts\encyclopedia.py render --publish --date 2026-12-12
```

출력은 `release\pub`에 남는다. 언어마다 PDF를 따로 만든다. 한국어판(`ko`)에는 한국어 모듈만, 영문판(`en`)에는 영어 모듈만 들어간다.
파일 이름은 `<file_prefix>_<Language>_Edition_pub`이다. `file_prefix`는 `encyclopedia.toml`의 `book.file_prefix`(예: `Cosmopedia_CS-ALGO`)다(예: `Cosmopedia_CS-ALGO_Korean_Edition_pub.pdf`, `Cosmopedia_CS-ALGO_English_Edition_pub.pdf`). 이름에 날짜와 해시를 넣지 않는다. 입력 해시와 발행일은 `-report.json`에 있다.
PDF 제목과 책갈피는 `book.title` 또는 언어별 `book.titles`에서 정한다. `book.cover_lines`를 지정하면 표지에는 이 문구를 대신 표시한다.

| 출력(언어마다 한 벌) | 내용 |
|---|---|
| `*.pdf` | 표지, 그 언어의 모듈을 설정 순서대로 묶은 본문, 상호 참조, 모든 표제어와 쪽 번호를 담은 색인, 뒷표지, 책갈피 |
| `*-CREDITS.tsv` | 그 판의 항목별 출처 제목·기관·위치·스냅숏·확인일·라이선스 |
| `*-report.json` | 언어, PDF 해시, 쪽 수, 항목 수, 항목별 쪽, 색인 항목 수와 쪽 범위, 뒷표지 쪽, 입력 해시 |

공개판(`release\pub`)의 기존 같은 이름 PDF는 덮어쓰지 않는다.
같은 날짜에 공개판을 다시 만들려면 기존 출력 파일을 별도로 보존한 뒤 해당 경로를 비워야 한다.
`release`의 PDF는 이름에 날짜와 해시가 없으므로 다시 렌더링하면 이전 파일을 대체한다. 공개판을 만들면 같은 판의 `release` 파일은 해시가 맞을 때만 정리한다.
보고서의 해시는 입력 식별자이며 PDF 바이트의 결정성을 보장하는 값이 아니다.

공개판 생성은 로컬 작업이다. Git 추가, 업로드, 공개 배포는 자동 실행하지 않는다.
배포할 때는 PDF와 출처표를 함께 검토하고 실제 자료의 조건을 따른다.
PDF와 함께 저작권 서적(`sources\private\reference`), 대조문과 검토 기록은 배포하지 않는다. 근거 기록은 `7z\evidence.7z`로 저장소에서만 공유한다.

## 4. 정리

2026-12-15부터 실제 원고의 `render`와 `render --publish`는 모든 언어판을 저장한 뒤 `post-update-clean`을 한 번 실행한다. `--sample`은 마지막 렌더링 기록과 자산 묶음을 바꾸지 않는다.

1. 보고서의 입력 기록, PDF와 출처표의 SHA-256, PDF 쪽 수를 확인한다.
   확인한 이번 렌더링의 보고서 JSON·출처표 TSV는 `tasklog.7z`, PDF는 `release_pub.7z`로 같은 출력 폴더에 압축한다(`release` 또는 `release\pub`). 압축 수준은 `-mx=9`이며 내부에는 파일명만 넣는다(`release` 경로 제외). 두 압축 파일 모두 임시 폴더에 풀어 목록·SHA-256을 대조한 뒤 기존 파일을 교체한다. 원본 출력은 지우지 않는다. 실패하면 후속 정리를 중단한다. `--sample`은 이 압축을 실행하지 않는다.
2. 7-Zip으로 글꼴·라이선스·SVG와 이번 빌드에 쓴 정본·출처(`data\entries.jsonl`, `data\sources.jsonl`)를 새로 묶는다. 임시 폴더에 풀어 입력 파일 목록과 해시를 대조한 뒤 `7z\*.7z`를 교체한다. 승인 양식(`publication-review*.json`)은 묶지 않는다.
3. 렌더링에 필요 없는 작업 파일인 그림 스크립트(`scripts\figs\*.py`)는 SVG와 함께 `7z\figures.7z`에, 원고(`drafts\first-edition`)는 `7z\drafts.7z`에 넣는다. 그다음 묶음과 내용이 같은 `figures\*.svg`, `data\*.jsonl`, `scripts\figs`, `drafts\first-edition`, `docs\*.jsonl`, `docs\headwords\*.jsonl` 파일을 지우고 폴더에 `.packed` 표시를 남긴다. 렌더링 뒤에 고친 파일과 `figures\svg-gallery.ps1`은 남기고, 생성물 `svg-gallery.html`은 지운다. Git에는 코드·문서와 `7z\*.7z`만 올라간다. `encyclopedia.py`의 모든 명령과 `scripts\batch.py`, `scripts\figures.py`는 시작할 때 `.packed` 표시가 있거나 빈 폴더만 묶음에서 다시 풀고, 있는 파일은 덮어쓰지 않는다. 원고나 그림을 직접 열거나 고치기 전에는 `uv run --locked python scripts\encyclopedia.py restore`를 실행한다. 별도로 만든 `7z\headwords.7z`는 자동 압축이 갱신하거나 삭제하지 않는다.
4. `out\prelayout`의 구역 캐시는 지우지 않는다. 이번 빌드가 쓰지 않은 구역 파일과 병합용 모듈 사본만 지우므로, 다음 렌더링은 바뀐 구역만 다시 조판한다. 캐시 전체를 비우려면 `clean`을 실행한다.
5. `docs\last-render.md`에 판별 파일명·항목 수·쪽 수·해시와 자산 해시를 기록한다. 이 파일은 로컬 기록이며 Git에 넣지 않는다. 기록의 출력 폴더는 초안 `release`, 승인 공개판 `release\pub`이다. 출판에 성공한 경우에만 같은 책·언어의 검토용 PDF·출처표·보고서를 정리한다. 해시가 없거나 달라진 검토본은 자동 삭제하지 않는다.

압축을 풀 때는 새 작업 폴더에서 첫 명령을 쓴다. 자산만 바꿨다면 두 번째 명령으로 PDF를 다시 만들지 않고 압축한다.

```powershell
uv run --locked python scripts\encyclopedia.py restore
uv run --locked python scripts\encyclopedia.py pack
```

`clean`은 구역 캐시(`out\prelayout`)를 지우고 빈 `out`을 없앤다. 그 밖의 파일이 남아 있으면 멈춘다. 중단된 작업의 파일은 생성 경로와 사용 여부를 먼저 확인한다. 검토가 끝난 견본과 임시 사본만 삭제한다. `tests\examples`는 회귀 테스트 입력이며, `drafts\first-edition`의 병합 전 원고는 후속 편집에 필요하다.

정적 자산과 정본 데이터는 `7z\*.7z`만 Git에 넣는다. `fonts`, `figures`, `data\*.jsonl`, 검토본, 환경 파일, 키, 승인 기록, 저작권 서적과 대조문은 제외한다. 이미 추적 중인 파일에는 `.gitignore`가 적용되지 않으므로 커밋 전 추적 목록도 확인한다.

## 명령 요약

`.\scripts\build.ps1`에서 `doctor`, `validate`, `prepare-review`, `render`, `clean`, `test`를 실행할 수도 있다.
`-Sample`, `-Publish`, `-Date`를 전달한다. 사용자 정의 입력 경로는 Python 명령을 사용한다.

자동 검사는 데이터 구조, 참조, 승인 상태와 문구 중복을 확인한다.
사실 검증, 법률 검토, 전체 본문의 무손실 조판과 육안 검사를 대신하지 않는다.
