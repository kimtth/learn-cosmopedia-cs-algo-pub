# 개발 안내

## 환경

Python 3.13 이상, [uv](https://docs.astral.sh/uv/), 7-Zip이 필요하다. PowerShell에서 실행하고 `$env:PYTHONUTF8='1'`을 설정한다.

새로 복제한 폴더에서는 먼저 글꼴과 그림을 복원한다. 작업 중인 자산 위에 덮어쓰지 않도록 `-aos`를 쓴다.

```powershell
Set-Location <저장소 폴더>
$env:PYTHONUTF8='1'
uv lock
uv run --locked python scripts\encyclopedia.py restore
uv sync --locked
.\scripts\build.ps1 doctor
.\scripts\build.ps1 validate -Sample
.\scripts\build.ps1 render -Sample
.\scripts\build.ps1 test
```

`uv.lock`은 커밋하지 않으므로 새로 복제한 폴더에서는 `uv lock`으로 먼저 만든다.

조판 견본은 `out\sample`에 언어별 PDF, 출처표, 보고서를 만든다. 견본은 실제 백과사전 본문이 아니며 출판할 수 없다. 실제 원고의 PDF는 `release`에 생긴다.

실제 렌더링의 후처리는 출력 폴더에 `tasklog.7z`(보고서·출처표)와 `release_pub.7z`(PDF)를 만든다. 내부 경로는 파일명만 사용하며 원본은 보존한다. `-mx=9`로 압축하고 풀어 목록·해시를 검증한 뒤 기존 압축 파일을 교체한다.

실제 원고를 렌더링하면 `post-update-clean`이 `7z\*.7z`를 다시 묶고, 묶음에 든 `figures\*.svg`, `data\*.jsonl`, `scripts\figs`, `drafts\first-edition` 파일을 지운다. PDF를 다시 만들 때는 묶음의 그림과 정본을 쓰고, 그림 스크립트와 원고는 그림·항목을 고칠 때만 필요하다. `encyclopedia.py`·`batch.py`·`figures.py`는 시작할 때 `.packed` 표시가 있는 폴더를 묶음에서 다시 푼다. 파일을 직접 열거나 고치기 전에는 다음을 실행한다.

```powershell
uv run --locked python scripts\encyclopedia.py restore
```

`render --jobs N`으로 구역 조판 프로세스 수를 정한다(기본 4, 이보다 많으면 이 PC에서 `BrokenProcessPool`이 난 적이 있다). 구역 캐시 `out\prelayout`은 렌더링 사이에 유지된다. 첫 렌더링이나 엔진 변경 뒤에는 모든 구역을 다시 조판하고, 본문만 바꾼 뒤에는 바뀐 구역만 다시 조판한다.

### 패키지 미러

`pyproject.toml`에는 패키지 색인을 적지 않으므로 기본값은 PyPI다. 사내 미러가 필요하면 저장소 밖에서 지정한다. 사용자 전역 `uv.toml`의 `index-url` 또는 환경 변수 `UV_DEFAULT_INDEX`를 쓴다.

```powershell
$env:UV_DEFAULT_INDEX='<미러의 simple 색인 URL>'
uv lock
uv sync --locked
```

`uv.lock`에는 잠글 때 쓴 색인 주소가 기록되므로 커밋하지 않는다. 미러나 잠금 파일을 바꾸면 출판 검토도 다시 만든다.

## 파일 안내

| 경로 | 용도 |
|---|---|
| `AGENTS.md` | 에이전트가 따라야 할 편집·검토·출판 규칙 |
| `.github\skills` | 집필, 조판, 출판, 정리, 쉬운 글쓰기 스킬 |
| `encyclopedia.toml` | 제목, 모듈, 언어, 입력 경로, 본문 라이선스 |
| `data\entries.jsonl` | 한국어판·영문판 정본 |
| `data\sources.jsonl` | 실제 출처 목록 |
| `drafts\first-edition` | 묶음별 원고(`batch-NN.*.jsonl`), 집필 계획(`plan.jsonl`), 분야 개관 계획(`overviews.jsonl`) |
| `tests\examples` | 출판 입력과 분리된 조판 견본. 테스트와 `--sample` 렌더링 입력 |
| `encyclopedia\layout.py` | 기존 레이아웃에서 분리한 3단 조판 엔진 |
| `encyclopedia\workflow.py` | 검증, 승인 해시, 초안·출판본 생성 |
| `encyclopedia\copy_gate.py` | 기존 문구 중복 검사 |
| `encyclopedia\assets.py` | 렌더링 자산 7z 묶음 생성과 복원 검증 |
| `scripts\build.ps1` | Windows용 명령 실행기 |
| `scripts\batch.py` | 묶음 원고 검사(`check NN`)와 정본 병합(`merge`) |
| `scripts\wiki.py` | `KIWIX_DIR` 폴더의 위키백과 덤프 조회 |
| `scripts\figures.py`, `scripts\figs` | 단계 그림(SVG) 생성. 묶음마다 `figs\batch_NN.py` |
| `figures\svg-gallery.ps1` | 그림 미리보기 HTML 생성 |
| `7z\*.7z` | Git에 넣는 자산 묶음. `fonts.7z`는 글꼴·라이선스, `figures.7z`는 SVG와 `scripts\figs` 그림 스크립트, `data.7z`는 정본·출처, `drafts.7z`는 원고, `docs.7z`는 조사용 JSONL을 담는다. `headwords.7z`는 표제어 폴더 전체, `evidence.7z`는 `sources\private`의 근거 기록·위키백과 발췌·검토 그림(저작권 서적 제외)을 담은 수동 묶음이며 자동 갱신되지 않는다. 근거를 고칠 때는 `7z x 7z\evidence.7z -aos`로 풀고, 고친 뒤 같은 파일 목록으로 다시 묶는다. 자동 압축은 `-mx=9`로 만든다. 기존 `scripts.7z`는 커밋하지 않는 로컬 백업이며, `figures.7z`에 그림 스크립트가 없는 구버전 환경의 복원에만 쓴다. |
| `docs\last-render.md` | 실제 원고 렌더링 후 자동 갱신하는 판별 출력 기록. 로컬 기록이며 커밋하지 않는다 |
| `tests` | 입력, 승인, 문구 중복과 실제 조판 회귀 테스트 |

## 집필에서 출판까지

1. [편집 규칙](editorial-rules.md)에 따라 수록 범위와 표제어를 정한다. 현재 범위는 [편찬 계획](editorial-plan.md)과 [표제어 엑셀](headwords/headword-candidates.xlsx)의 `첫판 작업` 시트에 있다.
2. 묶음별 원고를 `drafts\first-edition`에 쓰고 `uv run --locked python scripts\batch.py check NN`으로 검사한다.
3. `uv run --locked python scripts\batch.py merge`로 [데이터 형식](data-format.md)에 맞는 정본에 병합한다. `ALGO`는 `CS`로, `ALGO-EN`은 `CS-EN`으로 합쳐 언어마다 한 순서로 조판한다. 항목 ID는 그대로 둔다.
4. `.\scripts\build.ps1 validate`로 검사하고 `.\scripts\build.ps1 render`로 초안을 만든다.
5. [출판 절차](publishing.md)에 따라 사람이 검토한 뒤 출판본을 만든다.

초기 `book.text_license`는 비어 있다. 출처 권리와 승인도 자동으로 채우지 않는다. 따라서 실제 항목과 승인을 준비하기 전까지 공개판 생성은 의도적으로 차단된다.

## 다른 주제로 재사용

이 폴더를 새 위치로 복사하되 `.venv`, `out`, `release`, 저작권 서적과 대조문은 제외한다.
복사본에서 `encyclopedia.toml`을 바꾸고 `data`의 입력을 새로 작성한다.
`uv sync --locked`로 환경을 다시 만든다. 스크립트는 작업 폴더가 아니라 프로젝트 위치를 기준으로 경로를 찾는다.

레이아웃의 수치와 지원 범위는 [조판 안내](layout.md), 코드와 글꼴의 출처는 [재사용 내역](reuse.md)을 본다.
