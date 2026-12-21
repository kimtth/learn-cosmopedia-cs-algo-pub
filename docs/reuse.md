# 재사용 내역과 독립성

기준 프로젝트는 `kimtth/learn-cosmopedia`다.
이식 시 확인한 커밋은 `0700fd6788ed592ad8faef944a4a06303858d4bf`이며, 규칙은 당시 작업 트리도 참고했다.
이 문서는 출처 기록이다. 빌드가 그 저장소를 읽거나 연결할 필요는 없다.

## 가져온 구성

| 원래 구성 | 새 구성과 변경 |
|---|---|
| `encarta\pdf\build_pdf.py` | `encyclopedia\layout.py`. 지면 수치, 본문 흐름, 표, 수식, 그림 배치와 ToUnicode 복구를 재사용 |
| `pub-workflow\gate.py` | `encyclopedia\copy_gate.py`. 기존 문구 중복 검사 재사용 |
| `pub-workflow\ofl_fonts.py`의 글꼴 방침 | 필요한 OFL 글꼴을 직접 동봉. 설치 글꼴에 의존하는 대체 경로 제거 |
| `AGENTS.md`와 편집·공개판 지침 | 집필, 동일 대상, 출처, 승인과 정리의 공통 원칙을 독립 문서와 스킬로 정리 |
| `LICENSE` | 소프트웨어·문서와 제3자 본문·그림·글꼴의 이용 조건은 별개 |

## 근거 묶음

`7z\evidence.7z`의 `research-en`, `research-ko` 파일은 위키백과 덤프(ZIM)에서 뽑은 발췌다. 각 파일 첫 줄에 덤프 파일과 문서 경로가 있다. 위키백과 본문은 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)을 따르며, 재사용할 때 원문 문서와 기여자를 표시하고 같은 조건으로 배포한다. 근거 기록(`*.evidence.jsonl`)과 검토 그림은 이 프로젝트가 직접 만들었다.

## 글꼴

동봉 글꼴에는 각 파일의 저작권·라이선스 메타데이터가 남아 있다.
Liberation 글꼴의 라이선스는 원본 글꼴 묶음의 `Liberation-LICENSE.txt`를 함께 옮겼다.
Noto 라이선스는 2026-12-12에 다음 공식 저장소에서 확보했다.

| 글꼴 | 라이선스 출처 |
|---|---|
| Noto Serif KR·JP | https://github.com/notofonts/noto-cjk/blob/main/Serif/LICENSE |
| Noto Sans KR·JP | https://github.com/notofonts/noto-cjk/blob/main/Sans/LICENSE |
| Noto Sans | https://github.com/google/fonts/blob/main/ofl/notosans/OFL.txt |
| Noto Sans Math | https://github.com/google/fonts/blob/main/ofl/notosansmath/OFL.txt |
| Noto Sans Symbols 2 | https://github.com/google/fonts/blob/main/ofl/notosanssymbols2/OFL.txt |
| Noto Sans Mono | https://github.com/google/fonts/blob/main/ofl/notosansmono/OFL.txt (글꼴 파일: notofonts.github.io, 2026-12-14) |
| Gelasio Regular·Bold | https://github.com/SorkinType/Gelasio (SIL Open Font License 1.1) |

동봉한 CJK 파일은 이전 프로젝트에서 정적 굵기로 만든 OFL 글꼴이다.
`doctor`는 파일과 OFL 메타데이터를 확인한다. 공개판 검토는 실제 파일의 해시를 기록한다.
다른 글꼴로 교체하면 라이선스와 문자 범위를 확인하고 PDF를 다시 검토한다.
