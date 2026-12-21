---
name: post-update-clean
description: "render 또는 render --publish가 모든 언어판의 PDF·출처표·보고서를 만든 직후 한 번 실행한다. 자산 압축, 검토본 정리, 비밀 유출 방지와 문서 갱신을 확인한다."
---

# 출판 후 정리

1. `encyclopedia\workflow.py`의 `post_update_clean`이 자동 실행된다. `--sample`과 실패한 렌더링은 제외한다. 정리만 하려고 다시 렌더링하지 않는다.
   모든 언어판의 출력 검증 뒤 같은 출력 폴더에 `tasklog.7z`(보고서 JSON·출처표 TSV)와 `release_pub.7z`(PDF)를 `-mx=9`로 만든다. 이번 렌더링의 파일만 넣고, 내부에는 파일명만 둔다(`release` 폴더 제외). 임시 폴더에 풀어 파일 목록·SHA-256을 확인한 뒤 기존 압축 파일을 교체한다. 원본 출력은 보존하고, 실패하면 후속 삭제를 중단한다.
2. 전 판의 PDF·출처표 해시, 쪽 수와 입력 기록을 대조하고, 글꼴·라이선스·SVG와 이번 빌드의 정본·출처(`data\entries.jsonl`, `data\sources.jsonl`)만 `7z\*.7z`로 묶는다. 임시 폴더에 풀어 파일 목록과 SHA-256이 맞을 때만 교체한다. 실패하면 삭제를 중단한다.
3. 그림 스크립트(`scripts\figs`)는 SVG와 함께 `7z\figures.7z`에, 원고(`drafts\first-edition`)는 `7z\drafts.7z`에 묶는다. 묶음과 SHA-256이 같은 `figures\*.svg`, `data\*.jsonl`, `scripts\figs`, `drafts\first-edition`, `docs\*.jsonl`, `docs\headwords\*.jsonl` 파일을 지우고 `.packed` 표시를 남긴다. 이 파일들은 `7z` 폴더의 압축 파일로만 커밋된다. 렌더링 뒤에 바뀐 파일과 `figures\svg-gallery.ps1`은 남긴다. 다음 `encyclopedia.py`·`batch.py`·`figures.py` 명령이 표시된 폴더만 다시 푼다(`encyclopedia.py restore`로 직접 풀 수도 있다). 별도의 `7z\headwords.7z`는 자동 갱신하지 않는다.
4. `out\prelayout`의 구역 캐시는 남기고, 이번 빌드가 쓰지 않은 구역 파일과 모듈 병합 사본만 지운다. 캐시를 지우면 다음 렌더링이 모든 구역을 다시 조판한다.
5. 재렌더링이나 다음 작업에 필요한 정본·출처·계획·진행 중 원고·승인 기록·유일한 근거·자동 테스트 입력은 보존한다. `figures\svg-gallery.ps1`(그림 미리보기 스크립트)은 지우거나 옮기지 않는다. 생성물인 `svg-gallery.html`만 정리 대상이다. 공개판이 완성되면 해당 책·언어의 해시가 일치하는 검토 출력만 제거한다. 미완성 파일, 변경된 초안, 다른 작업의 파일은 건드리지 않는다.
6. `out`에 남은 파일은 사용 여부와 생성 경로를 확인한다. 불필요한 견본·임시 사본·로그는 확인한 경로만 삭제한다. 키·토큰·환경 파일의 내용을 출력하지 않는다. 원본 설정, 저작권 서적과 대조문은 로컬에만 보존한다.
7. `git status --short --untracked-files=all`과 `git ls-files`에서 비공개 파일과 압축 전 자산이 빠졌는지 확인한다. `.gitignore`는 이미 추적 중인 파일을 보호하지 않는다. 자산은 `7z` 폴더의 압축 파일만 커밋 대상으로 둔다. 자동 커밋·업로드하지 않는다.
8. `docs\last-render.md`의 자동 기록을 확인하고 변경 사항과 복원 방법은 `docs\publishing.md`와 `docs\development.md`에 반영한다. 삭제·보존·실패를 구분해 보고한다.
