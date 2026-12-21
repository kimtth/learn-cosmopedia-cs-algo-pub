# 소프트웨어 아키텍처 용어집: 전수 반영과 배치 계획

확인일: 2026-12-16. 원문: [Software Architecture Glossary](https://raw.githubusercontent.com/kimtth/software-architect-mindmap/refs/heads/main/Glossary.md). 원문은 세션에 캐시된 `Glossary.md`와 대조했다. 사용자 지정 주제와 첨부 카드 24개도 같은 범위에서 함께 다룬다. 이 문서는 집필 준비 목록이며 사실 조사·항목 승인·출판 완료를 뜻하지 않는다. 원문 정의를 복사하지 않았다.

## 범위와 판정 기준

- **전수 반영**: 용어집의 73개 절을 선별하지 않고 모두 반영한다. 중요 개념은 독립 항목, 기초·관련·비교 개념은 상위 항목 본문에 배치한다. 기존 항목은 실제 내용 차이가 확인된 경우에만 보강한다.
- `existing-entry-check`: 이름·별칭·정본 도입부를 대조한 기존 항목. 이 목록만으로 보강 필요성을 확정하지 않는다. `existing-augment-if-missing`은 실제 누락을 확인한 뒤 적용할 수 있는 후속 조치이며 이번 분류에 확정된 행은 없다.
- `standalone`: 독립 검색·설명 가치가 있는 명명 개념의 후보. 조사·승인을 뜻하지 않는다. `parent-entry`: 원문 절 제목이자 중항목의 구조. `parent-body`: 관련·기초·비교·그룹·다이어그램 노드. `inspect-source-asset`: 이미지·다이어그램·코드 자산의 별도 확인.
- `exact-name`은 대소문자·공백만 달라 같은 표제어임을 이름으로 확인한 상태다. `alias-match`는 정본 별칭, `normalized-name`은 하이픈·대시 표기 차이, `name-with-qualifier`는 정본 이름의 한정어, `canonical-name-component`는 이름의 일부, `canonical-text-abbreviation`은 정본 도입부의 약어, `semantic-equivalence`는 정본 도입부와 원문의 뜻을 대조한 상태다. `contextual-name-only`는 문맥상 같은 대상으로 쓰지 않는다. 후보 ID는 같은 대상 확정이나 정본 ID가 아니다.
- 원래 추적 목록의 754행, `term` 598행, 기존/후보 ID 및 기존 출현 위치는 보존했다. 보충한 `source-term`·`source-group`은 원문에 있으나 기존 파서가 놓친 명명 개념·그룹이며, `user-topic`은 사용자 요청에서 추가한 주제다. 전체 추적 목록의 행 수는 실제 새 표제어 수가 아니다.
- `parent_target`은 본문을 배치할 중항목이며 아직 정본 ID가 아니다. 같은 원문 절에 속한 사용자 지정 주제도 같은 목록에 넣었다. `origin`과 `source_status`로 원문·사용자 자료를 구분한다.

## 수량과 배치

| 기준 | 수량 |
|---|---:|
| 전체 추적 행 | 879 |
| 기존 추적 행 | 754 |
| 기존 추적의 용어(term) 행 | 598 |
| 원문 절(section) | 73 |
| 기존 추적의 그룹(group) | 29 |
| 기존 추적의 다이어그램 노드(diagram-term) | 37 |
| 기존 추적의 이미지 / 실제 Mermaid 다이어그램 / Java 코드 | 12 / 4 / 1 |
| 원문 보충 source-term / source-group | 61 / 33 |
| 사용자 지정 주제(user-topic) | 15 |
| 공급 기사(article-term) | 16 |
| 전체 배치: 기존 확인 / 신규 독립 후보 / 중항목 본문 / 절 제목 / 자산 확인 | 93 / 184 / 512 / 73 / 17 |
| 기준 598개 용어 배치: 기존 확인 / 독립 후보 / 중항목 본문 | 86 / 127 / 385 |
| 기존 추적의 원래 coverage: 기존 85 / 후보 52 / 신규 617 | 754 |
| 정본 ID를 가진 행(문맥 제외 포함): 기존 확인·절·자산 등 전체 | 101 |

같은 개념이 원문 여러 절에 나오면 행마다 출현 위치와 배치를 보존한다. 독립 후보 수는 중복을 합친 새 표제어 수가 아니다. 이미지 12개와 Mermaid 다이어그램 4개는 [자산 감사](software-architect-glossary-assets.md)에서 내용을 확인했으며, 그림 이용 권리와 사실의 독립 검증은 남아 있다. `Generic: PECS`의 `java`는 코드 블록이므로 다이어그램 수에서 제외하고 자산 확인 대상으로 유지한다.

## 기존 항목과 새 항목의 경계

- NAT는 `CS-N0052`·`CS-EN-N0052`와 연결한다. 기존 본문에 PAT와 출발지 주소 변경이 있었고, DNAT·SNAT 이름과 방향 비교를 보강했다. DNAT·SNAT는 독립 항목 초안 `CS-N0403`·`CS-N0404`와 영문 대응 항목으로 추가했다. 두 언어의 정본 병합과 검증을 마쳤으며, 공개 승인은 하지 않았다.
- 멱등성은 `CS-H01108`·`CS-EN-H01108`과 뜻을 대조했다. 백필은 별도 독립 후보이며, 멱등성과의 차이는 `멱등성과 백필`에서 설명한다. 불안정 테스트는 `Flaky Test` 절을 `소프트웨어 테스트` 중항목에서 추적하고 독립 후보로 남긴다.
- 스타 스키마는 `CS-N0112`·`CS-EN-N0112`와 정확히 일치한다. 원문 내용과의 실제 차이는 확인하지 않았다.
- `Model-View-Controller (MVC)`는 `CS-N0172`·`CS-EN-N0172`의 `MVC` 별칭과 연결한다. MVP와 MVVM은 원문 242·244행에서 별도 추적한다. MVU는 사용자 지정 주제이며 캐시 원문에서는 찾지 못했다. 세 패턴은 `UI 아키텍처 패턴`에서 역할과 갱신 방식을 비교한다.
- PE32, CLR 헤더(CLI 헤더), .NET 메타데이터, IL/CIL은 사용자 지정 주제다. `.NET 실행 파일 구조` 중항목에서 구성 요소와 관계를 구분한다. 일반 메타데이터(`CS-N0116`·`CS-EN-N0116`)와 .NET 메타데이터는 같은 대상으로 단정하지 않는다.
- 온톨로지, RDF, RDFS, OWL, SHACL, Turtle/TTL은 사용자 지정 주제로 같은 목록에 넣었다. `시맨틱 웹과 온톨로지`에서 관계를 설명한다. RDF 후보 `H03407`은 보존했다. `H03364`는 온톨로지 학습 후보이므로 일반 온톨로지와 같은 대상으로 확정하지 않는다. Turtle의 TTL은 DNS TTL과 구분한다.
- 데이터 메시, 메달리온 아키텍처는 `데이터 플랫폼 아키텍처`에서 비교한다. 패스키, WebAuthn, SSO, ReBAC, Zanzibar는 `인증·권한 모델`에서 연결한다. MCP, A2A는 `AI 에이전트와 도구 프로토콜`에서 비교한다.
- `System Design Terminology 101`의 번호가 붙은 118개 개념은 원문과 행별로 모두 확인했다. 13개 원문 그룹을 중항목 목차로 쓴다. 기존 독립 항목은 연결하고, 중복·기초 개념은 다시 장문으로 쓰지 않는다.
- `Type`은 SCD 표의 열 제목, `Algorithm`은 리더 선출 절의 열 제목이다. 기존 ID는 보존하되 문맥상 연결하지 않는다. `Implication`은 에이전트 절의 결론 제목이며 기존 후보의 논리 함의와 구분한다.

## 공급 자료 교차 대조: 24개 카드

카드와 용어집은 별개 요청이 아니라 같은 범위다. 카드 13의 VQ-VAE와 카드 22의 VLA–VQ-VAE 관계를 모두 같은 추적 목록에서 연결한다. 카드 22의 51% 공격 판정은 취소했으며 해당 주제는 이 이미지에서 추가하지 않는다.

| 카드 | 표제어 | 판정·묶음 |
|---:|---|---|
| 1 | MeanFlow | 독립 후보; 생성 모형·흐름 기반 방법과 비교 |
| 2 | 공간 채움 곡선 / Z-Order / 힐버트 곡선 | 중항목 후보; `공간 채움 곡선`에서 비교 |
| 3 | Classifier-Free Guidance | 독립 후보; 생성 모형의 조건부 안내 |
| 4 | RAFT | 기존 `ALGO-H00840`·`ALGO-EN-H00840`; 라프트 합의 알고리즘 |
| 5 | JiT / Just Image Transformers | 독립 후보; JIT 컴파일과 구분 |
| 6 | Prequal | 독립 후보; 유튜브 로드밸런서 사례로 표시, 로드밸런싱 중항목과 연결 |
| 7 | 3D Gaussian Splatting | 독립 후보; 3D 표현·렌더링 |
| 8 | eBPF / XDP | 독립 후보 둘과 비교 중항목 |
| 9 | Flow Matching | 독립 후보; 생성·확산 모형과 비교 |
| 10 | 최대우도법 / Maximum Likelihood Estimation | 독립 후보; 통계 추정 중항목과 연결 |
| 11 | e-means | 독립 후보; k-means와 구분, 원문·논문 확인 필요 |
| 12 | K-means | 기존 `ALGO-H00478`·`ALGO-EN-H00478`; k-평균 군집화 |
| 13 | VQ-VAE | 독립 후보 유지; 벡터 양자화·오토인코더와 연결 |
| 14 | XSA (Exclusive Self-Attention) | 독립 후보; 사용자 제공 정식 명칭을 반영, 세부 내용은 조사 대기 |
| 15 | 로렌츠와 리틀 / Tail Latency | 중항목 후보; 꼬리 지연에서 로렌츠 곡선·리틀의 법칙 연결 |
| 16 | 커널 밀도 추정 / Kernel Density Estimation | 독립 후보; 통계 추정 중항목과 연결 |
| 17 | 라그랑주 승수법 / Lagrange Multipliers | 독립 후보; 제약 최적화 중항목과 연결 |
| 18 | 가중치를 직접 고치는 AI | 독립 후보 보류; 모델 편집 또는 신경망 가중치 직접 수정의 정식 표제어 확인 필요 |
| 19 | FastCDC | 독립 후보; 콘텐츠 정의 청킹·중복 제거와 연결 |
| 20 | 스펙트럼 편향 / Spectral Bias | 독립 후보; 신경망 학습의 주파수 편향 |
| 21 | RoPE / Rotary Positional Embedding | 독립 후보; 위치 인코딩 |
| 22 | VLA (Vision-Language-Action) / VQ-VAE | VLA 독립 후보; 카드 13의 VQ-VAE와 연결. 카드 22의 관계를 추적하며 VQ-VAE를 중복 새 항목으로 만들지 않음 |
| 23 | SIEVE | 독립 후보; 캐시 교체 알고리즘, 에라토스테네스의 체와 구분 |
| 24 | 레지스터 토큰 / Register Tokens | 독립 후보; 카드의 `META`·`Vision Transformers Need Registers` 표시 |

## 공급 기사 교차 대조: RL 에이전트 보상 설계

[How Top AI Labs Are Building RL Agents in 2026](https://blog.dailydoseofds.com/p/how-top-ai-labs-are-building-rl-agents) (Avi Chawla, 2026-04-27)은 용어집·카드와 같은 범위에서 다룬다. 기사 본문을 확인했으며, Universal Verifiers의 세부는 글에서도 공개되지 않았다고 하므로 공식 자료 확인 전에는 확정하지 않는다.

- 기존 정본: 강화 학습 `CS-H00637`·`CS-EN-H00637`, RLHF `CS-H03404`·`CS-EN-H03404`. PPO는 기존 후보 `H03385`이며 정본 항목이 아니다.
- 독립 후보: GRPO, RLVR, RULER, Constitutional AI, Universal Verifiers, LLM-as-judge, OpenPipe ART. Universal Verifiers의 세부는 미확인이다.
- 중항목 본문: reward model, critic/value model, reference policy, KL penalty, trajectory/group, custom rubric. `RL 에이전트 보상 설계`에서 관계를 비교한다.

## 73개 절 전수 체크리스트

각 절의 체크는 반영 위치를 지정했다는 뜻이다. 조사·집필·승인을 완료했다는 뜻이 아니다. 아래 표 뒤에 각 절의 전체 이름을 배치별로 나열했다. `기존`은 정본 확인, `독립`은 후보, `본문`은 중항목의 본문, `그룹`은 원문 하위 묶음, `자산`은 별도 확인이다.

| 번호 | 원문 절 | 줄 | 중항목 | 용어 | 기존 | 독립 | 본문 | 그룹 | 자산 |
|---:|---|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | [x] 20 Software Engineering Laws | 104 | 소프트웨어 엔지니어링 법칙 | 21 | 2 | 6 | 19 | 6 | 0 |
| 2 | [x] 9 Clean Code Principles | 147 | 클린 코드 원칙 | 9 | 0 | 0 | 9 | 0 | 0 |
| 3 | [x] Agent Landscape | 163 | AI 에이전트와 도구 프로토콜 | 8 | 0 | 3 | 5 | 0 | 0 |
| 4 | [x] AI Engineering 101 | 180 | AI 엔지니어링 기초 | 29 | 2 | 9 | 18 | 0 | 0 |
| 5 | [x] API Gateway vs Load Balancer | 208 | API 게이트웨이와 로드밸런서 | 2 | 1 | 1 | 0 | 0 | 0 |
| 6 | [x] API Protocols | 217 | API 프로토콜 | 0 | 0 | 0 | 0 | 0 | 1 |
| 7 | [x] Architecture Styles, Patterns, and Design Patterns | 225 | 소프트웨어 아키텍처 스타일 | 14 | 2 | 4 | 8 | 0 | 0 |
| 8 | [x] Architecture Documentation (C4, ADR, arc42) | 259 | 소프트웨어 아키텍처 문서화 | 4 | 0 | 3 | 1 | 0 | 0 |
| 9 | [x] Layered → Clean → Hexagonal Architecture (Ports and Adapters) | 271 | 계층형·클린·헥사고날 아키텍처 | 8 | 0 | 0 | 8 | 0 | 0 |
| 10 | [x] Azure vs AWS vs GCP in Cloud Network | 287 | 클라우드 네트워크 비교 | 17 | 0 | 0 | 26 | 9 | 0 |
| 11 | [x] B-Tree vs LSM Tree vs Bloom Filter | 364 | B 트리·LSM 트리·블룸 필터 | 3 | 3 | 0 | 0 | 0 | 0 |
| 12 | [x] Cloud Design Patterns | 374 | 클라우드 설계 패턴 | 29 | 4 | 9 | 16 | 0 | 0 |
| 13 | [x] Compiler Framework: LLVM vs GCC | 410 | 컴파일러 프레임워크 비교 | 3 | 0 | 2 | 1 | 0 | 0 |
| 14 | [x] Concurrency vs Parallelism | 422 | 동시성과 병렬성 | 4 | 1 | 1 | 2 | 0 | 0 |
| 15 | [x] CPU 101 | 433 | CPU와 실행 구조 | 8 | 0 | 1 | 24 | 0 | 1 |
| 16 | [x] Cracking Coding Interviews | 526 | 코딩 면접과 알고리즘 | 16 | 8 | 5 | 3 | 0 | 0 |
| 17 | [x] Data Engineering & Data Scientists Vocab 101 | 554 | 데이터 엔지니어링과 데이터 과학 어휘 | 0 | 0 | 0 | 8 | 8 | 8 |
| 18 | [x] Data Management in Distributed Systems (Partitioning, Shuffling and Bucketing) | 608 | 분산 데이터 관리 | 3 | 0 | 0 | 3 | 0 | 0 |
| 19 | [x] Data mesh | 618 | 데이터 플랫폼 아키텍처 | 4 | 0 | 1 | 3 | 0 | 0 |
| 20 | [x] Database Normalization | 629 | 데이터베이스 정규화 | 5 | 1 | 0 | 5 | 0 | 0 |
| 21 | [x] Deployment Styles: Blue/Green, Canary, and A/B | 644 | 배포와 실험 전략 | 3 | 0 | 3 | 0 | 0 | 0 |
| 22 | [x] Distributed system 101 | 654 | 분산 시스템 기초 | 20 | 4 | 2 | 15 | 1 | 0 |
| 23 | [x] DNS 101 | 686 | DNS와 이름 해석 | 17 | 3 | 0 | 15 | 1 | 0 |
| 24 | [x] DevOps, Platform Engineering and SRE (site reliability engineering) | 721 | DevOps·플랫폼 엔지니어링·SRE | 3 | 0 | 3 | 0 | 0 | 0 |
| 25 | [x] Domain-Driven Design (DDD) | 733 | 도메인 주도 설계 | 8 | 0 | 6 | 2 | 0 | 0 |
| 26 | [x] Flaky Test | 748 | 소프트웨어 테스트 | 0 | 0 | 0 | 0 | 0 | 0 |
| 27 | [x] Gartner's PACE Layered Application Strategy | 756 | Gartner PACE 계층형 애플리케이션 전략 | 0 | 0 | 0 | 0 | 0 | 0 |
| 28 | [x] Generic: PECS (Producer Extends, Consumer Super) | 764 | 코드 재사용과 타입 기법 | 2 | 0 | 0 | 2 | 0 | 1 |
| 29 | [x] Hadoop Ecosystem | 791 | Hadoop 생태계와 클라우드 비교 | 10 | 0 | 0 | 11 | 1 | 0 |
| 30 | [x] Idempotent, Backfill | 809 | 멱등성과 백필 | 2 | 1 | 1 | 0 | 0 | 0 |
| 31 | [x] Jevons paradox | 818 | 제본스 역설 | 4 | 0 | 1 | 3 | 0 | 0 |
| 32 | [x] JIT vs AOT | 829 | JIT와 AOT 컴파일 | 2 | 1 | 1 | 0 | 0 | 0 |
| 33 | [x] Kubernetes Networking and Traffic Exposure | 837 | 쿠버네티스 네트워킹 | 14 | 0 | 5 | 9 | 0 | 0 |
| 34 | [x] Landing zone | 863 | 랜딩 존 | 1 | 0 | 0 | 1 | 0 | 0 |
| 35 | [x] Lehman's laws of software evolution | 871 | 리먼의 소프트웨어 진화 법칙 | 4 | 0 | 1 | 3 | 0 | 0 |
| 36 | [x] LLM Optimization | 882 | LLM 최적화 | 14 | 0 | 2 | 13 | 1 | 0 |
| 37 | [x] Measuring Engineering Productivity (DORA, SPACE, DX Core 4, DevEx) | 921 | 소프트웨어 전달·운영 지표 | 4 | 0 | 4 | 0 | 0 | 0 |
| 38 | [x] Medallion Architecture | 934 | 데이터 플랫폼 아키텍처 | 0 | 0 | 0 | 0 | 0 | 0 |
| 39 | [x] Memory Consistency Model (SC vs TSO vs Relaxed) | 942 | 메모리 일관성 모델 | 4 | 0 | 0 | 4 | 0 | 0 |
| 40 | [x] Message Broker Pattern | 957 | 메시지 브로커 패턴 | 5 | 0 | 3 | 2 | 0 | 1 |
| 41 | [x] Mixin | 971 | 코드 재사용과 타입 기법 | 0 | 0 | 0 | 0 | 0 | 0 |
| 42 | [x] Network Design 101 | 979 | 네트워크 설계 기초 | 14 | 1 | 12 | 5 | 4 | 1 |
| 43 | [x] OKR (From OKR to Work item) | 1083 | OKR과 작업 항목 | 6 | 0 | 0 | 11 | 5 | 0 |
| 44 | [x] OLAP vs OLTP | 1119 | OLAP와 OLTP | 2 | 2 | 0 | 0 | 0 | 0 |
| 45 | [x] Passkey | 1128 | 인증·권한 모델 | 3 | 0 | 2 | 1 | 0 | 0 |
| 46 | [x] Popular Enterprise Architecture Frameworks | 1140 | 엔터프라이즈 아키텍처 프레임워크 | 8 | 0 | 8 | 0 | 0 | 0 |
| 47 | [x] Principles & Concepts: YAGNI, KISS, DRY, CAP, PACELC, ACID, BASE | 1148 | 아키텍처 원칙과 일관성 | 7 | 0 | 0 | 7 | 0 | 0 |
| 48 | [x] Public Cloud Security Services (TCP/IP Model) | 1162 | 클라우드 보안 서비스 | 5 | 0 | 0 | 5 | 0 | 0 |
| 49 | [x] Push & Pull Model in Azure | 1177 | Azure 푸시·풀 모델 | 8 | 0 | 0 | 8 | 0 | 0 |
| 50 | [x] RBAC vs ReBAC | 1195 | 인증·권한 모델 | 2 | 0 | 2 | 0 | 0 | 0 |
| 51 | [x] Reactive Programming vs Event-Driven Architecture | 1203 | 반응형 프로그래밍과 이벤트 기반 아키텍처 | 2 | 0 | 0 | 2 | 0 | 0 |
| 52 | [x] Real-time Communication and Messaging (MQTT, AMQP and WebSocket) | 1211 | 실시간 통신과 메시징 | 3 | 1 | 2 | 0 | 0 | 0 |
| 53 | [x] Scaling a system 101 | 1220 | 시스템 확장 | 8 | 0 | 0 | 8 | 0 | 0 |
| 54 | [x] Security Words 101 | 1236 | 보안 용어 | 39 | 1 | 9 | 29 | 0 | 0 |
| 55 | [x] SLA, SLO, and SLI | 1291 | 소프트웨어 전달·운영 지표 | 3 | 0 | 3 | 0 | 0 | 0 |
| 56 | [x] Slowly Changing Dimensions (SCD) | 1301 | 느리게 변하는 차원 | 5 | 0 | 1 | 4 | 0 | 0 |
| 57 | [x] Software Defined Networking (SDN) | 1316 | 소프트웨어 정의 네트워킹 | 2 | 0 | 0 | 11 | 0 | 1 |
| 58 | [x] Space-Based Architecture vs Cell-Based Architecture | 1346 | 스페이스 기반과 셀 기반 아키텍처 | 2 | 0 | 2 | 0 | 0 | 0 |
| 59 | [x] SSG: Static site generator list | 1355 | 정적 사이트 생성기 | 0 | 0 | 0 | 0 | 0 | 0 |
| 60 | [x] SSO (Single Sign-On) | 1363 | 인증·권한 모델 | 7 | 0 | 3 | 5 | 1 | 0 |
| 61 | [x] Web Auth History | 1392 | 웹 인증의 변화 | 9 | 0 | 0 | 9 | 0 | 0 |
| 62 | [x] Star Schema | 1412 | 스타 스키마 | 0 | 1 | 0 | 0 | 0 | 0 |
| 63 | [x] System Design Napkin Math | 1420 | 시스템 설계 계산 | 21 | 0 | 0 | 23 | 2 | 0 |
| 64 | [x] System Design Patterns 101 | 1460 | 시스템 설계 패턴 | 61 | 15 | 26 | 30 | 10 | 0 |
| 65 | [x] System Design Terminology 101 | 1591 | 시스템 설계 용어 101 | 118 | 29 | 21 | 81 | 13 | 0 |
| 66 | [x] Systolic Array in TPU | 1782 | TPU 시스톨릭 배열 | 0 | 0 | 0 | 0 | 0 | 0 |
| 67 | [x] Test-Driven Development | 1792 | 소프트웨어 테스트 | 8 | 2 | 0 | 7 | 0 | 0 |
| 68 | [x] Top 20 System Design Concepts | 1807 | 시스템 설계 개념 20 | 0 | 0 | 0 | 0 | 0 | 1 |
| 69 | [x] Top Leader Election Algorithms in Distributed Databases | 1815 | 분산 데이터베이스의 리더 선출 | 10 | 7 | 2 | 1 | 0 | 0 |
| 70 | [x] Transfer Learning, Fine-tuning, Multitask Learning and Federated Learning | 1833 | 전이·미세 조정·다중 작업·연합 학습 | 0 | 0 | 0 | 0 | 0 | 1 |
| 71 | [x] Web Services and APIs (SOAP, RestAPI, GraphQL, gRPC and Kafka) | 1841 | 웹 서비스와 API | 5 | 2 | 3 | 0 | 0 | 0 |
| 72 | [x] Windows UI Development Frameworks | 1852 | Windows UI 개발 프레임워크 | 5 | 0 | 3 | 13 | 0 | 1 |
| 73 | [x] Zanzibar | 1910 | 인증·권한 모델 | 7 | 0 | 0 | 7 | 0 | 0 |

### 절별 전체 이름과 배치

#### 1. 20 Software Engineering Laws

- **기존**: CAP Theorem; Amdahl's Law
- **독립**: Gall's Law; Conway's Law; Hyrum's Law; Brooks's Law; Goodhart's Law; Postel's Law
- **본문**: KISS; Zawinski's Law; Ringelmann Effect; Price's Law; Hofstadter's Law; Dunning-Kruger Effect; Parkinson's Law; Gilb's Law; Knuth's Optimization Principle; Murphy's Law; Sturgeon's Law; Cunningham's Law; Takeaway
- **그룹**: How systems get built; How teams lose speed; Why plans drift; How metrics distort work; What breaks under load; How to judge better

#### 2. 9 Clean Code Principles

- **본문**: Avoid Duplicates; Meaningful Names; Small Functions; Readable Code; Single Responsibility Principle; Consistent Formatting; Error Handling; Write Tests; Refactor Regularly

#### 3. Agent Landscape

- **독립**: Agent; MCP; A2A
- **본문**: Capability layers (Weights → Context → Harness); Weights; Context; Harness; Implication

#### 4. AI Engineering 101

- **기존**: Fine-tuning; Vector database
- **독립**: RAG (retrieval-augmented generation); Ontology; RDF; RDFS; OWL; SHACL; Turtle / TTL; VLA; VQ-VAE
- **본문**: AI, machine learning, deep learning, and AI engineering; Dataset, feature, and label; Train, validation, and test sets; Model, parameter, and hyperparameter; Tensor and neural network; Loss, gradient descent, and backpropagation; Training and inference; Overfitting and generalization; Token and tokenizer; Embedding and vector similarity; Transformer and self-attention; LLM and context window; Prompt, system prompt, and sampling; Tool calling and MCP; Agent and workflow; Evaluation; Guardrails, hallucination, and alignment; Production operations

#### 5. API Gateway vs Load Balancer

- **기존**: Load Balancer
- **독립**: API Gateway

#### 6. API Protocols

- **자산**: files/images/api_protocols.png

#### 7. Architecture Styles, Patterns, and Design Patterns

- **기존**: Microservices; Model-View-Controller (MVC)
- **독립**: Domain-Driven Design; Model-View-Presenter (MVP); Model–View–Viewmodel (MVVM); MVU
- **본문**: Monolith; Layered; Event-driven; Self-contained Systems; Space-Based; Creational; Structural; Behavioral

#### 8. Architecture Documentation (C4, ADR, arc42)

- **독립**: C4 model; ADR; arc42
- **본문**: Relationship

#### 9. Layered → Clean → Hexagonal Architecture (Ports and Adapters)

- **본문**: Layered; Hexagonal; Onion; Clean; Layered → Hexagonal; Hexagonal → Onion; Onion → Clean; Trade-off

#### 10. Azure vs AWS vs GCP in Cloud Network

- **본문**: Scenario; VNet ↔ VNet / VPC ↔ VPC; On-Prem ↔ VNet/VPC; VNet/VPC ↔ Internet; Subnet Traffic Control; Level; Organization Level; Grouping Level; IAM/Billing Unit; Resource Level; Feature; Subnet Scope; Public/Private Setup; Firewall Controls; Secondary IP Ranges; HA / Kubernetes Fit; NAT Gateway
- **그룹**: Cloud Network Structures; Traffic Between VNet or VPC; Regional Traffic; Hybrid Connectivity; Connectivity Scenarios; Gateway Types in Azure; Public IP vs Private IP; Cloud Resource Hierarchy; Subnet Comparison

#### 11. B-Tree vs LSM Tree vs Bloom Filter

- **기존**: B-Tree; LSM Tree; Bloom Filter

#### 12. Cloud Design Patterns

- **기존**: Event Sourcing; Materialized View; Sharding; Message Broker
- **독립**: Cache-Aside; CQRS; Strangler Fig; Anti-Corruption Layer; Bulkhead; Sidecar; BFF; Retry; Circuit Breaker
- **본문**: Data Management; Design and Implementation; Messaging; Queue-Based Load Leveling; Publisher-Subscriber; Competing Consumers; Pipes and Filters; Security; Valet Key; Gatekeeper; Federated Identity; Secret Store; Validation; Reliability; Throttling; Health Endpoint Monitoring

#### 13. Compiler Framework: LLVM vs GCC

- **독립**: GCC; LLVM
- **본문**: Key Differences

#### 14. Concurrency vs Parallelism

- **기존**: Concurrency
- **독립**: Parallelism
- **본문**: Rule of thumb; Example

#### 15. CPU 101

- **독립**: Preemptive Multitasking
- **본문**: "Bootloader (GRUB)"; "UEFI / BIOS"; "Kernel Init (rings \| page tables \| IDT \| scheduler)"; "Init Process (PID 1)"; "fork()"; "exec()"; "IDT Handlers (syscalls \| interrupts)"; "User Pages (Ring 3)"; "Instruction Pointer (IP)"; "Registers (eax, ebx, ...)"; "⚑ Not all operations go to kernel arithmetic \| logic \| local memory stay in Ring 3 - no mode switch"; "MMU Memory Management Unit (translate + ring protection)"; "Page Table"; "Kernel Pages (Ring 0)"; "⚑ User code is handed over to kernel via SYSCALL Kernel manages system interactions (files \| network \| memory) User gets result back in rax"; "Hardware Timer Interrupt (PIT)"; "Scheduler"; Fetch-Execute Cycle; Registers; Privilege Rings (Kernel vs User mode); System Calls (Syscalls); Paging & Virtual Memory; Boot → Run sequence; fork & exec pattern
- **자산**: mermaid

#### 16. Cracking Coding Interviews

- **기존**: Dynamic Programming; Tree Traversal; Binary Search; Array; Backtracking; Combination; Trie; Big-O-Notation
- **독립**: Two Pointers; Sliding Window; Word Break; Bit Manipulation; Monotonic Stack
- **본문**: Intervals; DFS-BFS; Sum

#### 17. Data Engineering & Data Scientists Vocab 101

- **그룹**: Data engineering Vocab 101; 75 Key Terms That Data Scientists Remember by Heart; A Comprehensive NumPy Cheat Sheet Of 40 Most Used Methods; 15 Pandas ↔ Polars ↔ SQL ↔ PySpark Translations; 11 Key Probability Distributions; 6 Must-Know Types of Clustering Algorithms in Machine Learning; 25 Most Important Mathematical Definitions in Data Science; 10 Regression and Classification Loss Functions
- **자산**: files/images/data-engineering-101.jpg; files/images/dailydoseofds01.png; files/images/dailydoseofds02.png; files/images/dailydoseofds03.png; files/images/dailydoseofds04.png; files/images/dailydoseofds05.png; files/images/dailydoseofds06.png; files/images/dailydoseofds07.png

#### 18. Data Management in Distributed Systems (Partitioning, Shuffling and Bucketing)

- **본문**: Partitioning; Shuffling; Bucketing

#### 19. Data mesh

- **독립**: Data mesh; Data mesh
- **본문**: Four principles; Why teams adopt it; Trade-off

#### 20. Database Normalization

- **기존**: Database Normalization
- **본문**: Normalization Stage; 1st Normal Form (1NF); 2nd Normal Form (2NF); 3rd Normal Form (3NF); BCNF

#### 21. Deployment Styles: Blue/Green, Canary, and A/B

- **독립**: Blue/Green Deployment; Canary Deployment; A/B Testing

#### 22. Distributed system 101

- **기존**: Leader Election; Raft; Paxos; CAP Theorem
- **독립**: Bully; CQRS (Command Query Responsibility Segregation)
- **본문**: Category; Communication; Coordination; Scalability Techniques; Resiliency Techniques; Vertical Scaling vs Horizontal Scaling; Failure Detection - Heartbeat mechanism & Gossip protocol; Event Ordering and Timing - Lamport Clocks vs Vector Clocks; Algorithm; Data Consistency - Linearizability vs Sequential Consistency vs Eventual Consistency; Data Partitioning - Range-based partitioning vs Hash-based partitioning vs Consistent hashing; Replication - Single-leader vs Multi-leader vs Leaderless; Lamport Clock; Vector Clock
- **그룹**: Core components

#### 23. DNS 101

- **기존**: Azure; AWS; GCP
- **본문**: Topic; Resolution path; Common records; TTL; Private DNS; Split-horizon DNS; Most specific private suffix wins; Private match beats public DNS; Public DNS is fallback; Enterprise pattern; Cloud; Typical uses; Design cautions; DNS
- **그룹**: Private DNS priority rule

#### 24. DevOps, Platform Engineering and SRE (site reliability engineering)

- **독립**: DevOps; SRE; Platform Engineering

#### 25. Domain-Driven Design (DDD)

- **독립**: Domain-Driven Design (DDD); Ubiquitous Language; Bounded Contexts; Entities and Value Objects; Aggregates; Domain Events; Repositories
- **본문**: Focus on the Core Domain; Continuous Collaboration

#### 26. Flaky Test

- **독립**: Flaky Test

#### 27. Gartner's PACE Layered Application Strategy

- **독립**: Gartner's PACE Layered Application Strategy

#### 28. Generic: PECS (Producer Extends, Consumer Super)

- **본문**: Pepper Cola; Corn Salsa
- **자산**: java

#### 29. Hadoop Ecosystem

- **본문**: HDFS (File Storage); YARN (Resource Management); MapReduce (Data Processing); Spark (Fast Data Processing); PIG, HIVE (Query Data); HBase (NoSQL DB); Mahout, Spark MLLib (ML Libraries); Solar, Lucene (Search/Index); Zookeeper (Cluster Management); Oozie (Job Scheduling)
- **그룹**: Hadoop vs Azure, AWS, GCP

#### 30. Idempotent, Backfill

- **기존**: Idempotent
- **독립**: Backfill

#### 31. Jevons paradox

- **독립**: Jevons paradox; Jevons paradox
- **본문**: Classic example; Software example; Design implication

#### 32. JIT vs AOT

- **기존**: JIT
- **독립**: AOT

#### 33. Kubernetes Networking and Traffic Exposure

- **독립**: Flannel; Cilium; MetalLB; Traefik; NGINX Ingress
- **본문**: CNI; Lightweight Kubernetes; Traffic layers; Component; Minikube; K3s; ServiceLB (Klipper); Linkerd or Istio; Decision guide

#### 34. Landing zone

- **본문**: platform landing zone

#### 35. Lehman's laws of software evolution

- **독립**: Lehman's laws of software evolution; Lehman's laws
- **본문**: Key ideas; Practical reading; Management implication

#### 36. LLM Optimization

- **독립**: Model Compression; KV Cache
- **본문**: LLM optimization; Evaluation loop; *Adapters*; Attention & Architecture; *Capacity routing*; Decoding; Batching & Scheduling; Parallelism & Kernels; Application Caching; Input / Output Shaping; Routing & Cost; Rule of thumb
- **그룹**: Production optimization stack (9 categories)

#### 37. Measuring Engineering Productivity (DORA, SPACE, DX Core 4, DevEx)

- **독립**: DORA; SPACE; DX Core 4; DevEx

#### 38. Medallion Architecture

- **독립**: Medallion Architecture

#### 39. Memory Consistency Model (SC vs TSO vs Relaxed)

- **본문**: MIPS R10000; x86 CPU.; Relaxed; ARM and RISC-V

#### 40. Message Broker Pattern

- **독립**: Transactional Outbox; CQRS; Saga Pattern
- **본문**: CQRS + Event Sourcing; Competing Consumers
- **자산**: files/images/message-broker-patterns.png

#### 41. Mixin

- **독립**: Mixin

#### 42. Network Design 101

- **기존**: NAT
- **독립**: RIPv2; OSPF; EIGRP; BGP; L2 Switch; L3 Switch; VLAN; ICMP; SNMP; ARP; DNAT; SNAT
- **본문**: PAT
- **그룹**: Routing Protocols; Network Functions / Devices; VLAN vs VNET vs VPC; E2E Network flow
- **자산**: mermaid

#### 43. OKR (From OKR to Work item)

- **독립**: OKR (From OKR to Work item)
- **본문**: Task; Story; Epic; Initiative; Key Result; Objective
- **그룹**: Core point; Hierarchy (simplified); Key meanings (ultra-brief); Example; Important

#### 44. OLAP vs OLTP

- **기존**: OLAP; OLTP

#### 45. Passkey

- **독립**: Passkey; WebAuthn; FIDO2
- **본문**: Technology

#### 46. Popular Enterprise Architecture Frameworks

- **독립**: TOGAF; Zachman; Federal Enterprise Architecture (FEA); Gartner Enterprise Architecture Framework; Business Architecture Guild's BIZBOK; Department of Defense Architecture Framework (DoDAF); ArchiMate; Sherwood Applied Business Security Architecture (SABSA)

#### 47. Principles & Concepts: YAGNI, KISS, DRY, CAP, PACELC, ACID, BASE

- **본문**: YAGNI (You Aren't Gonna Need It); KISS (Keep It Simple, Stupid); DRY (Don't Repeat Yourself); CAP Theorem (Consistency, Availability, Partition Tolerance); PACELC (Partition Tolerance, Availability, Consistency, Else Latency/Consistency); ACID (Atomicity, Consistency, Isolation, Durability); BASE (Basically Available, Soft State, Eventually Consistent)

#### 48. Public Cloud Security Services (TCP/IP Model)

- **본문**: TCP/IP Layer; Network Interface (Link); Internet Layer (IP & Routing); Transport Layer (Ports, Sessions); Application Layer (Identity, Access)

#### 49. Push & Pull Model in Azure

- **본문**: Service; Cosmos DB; Azure Blob Storage; Azure Event Hubs; Azure Queue Storage; Azure Table Storage; SQL Database; Azure Data Lake

#### 50. RBAC vs ReBAC

- **독립**: RBAC; ReBAC

#### 51. Reactive Programming vs Event-Driven Architecture

- **본문**: Event-Driven; Reactive

#### 52. Real-time Communication and Messaging (MQTT, AMQP and WebSocket)

- **기존**: WebSocket
- **독립**: MQTT; AMQP

#### 53. Scaling a system 101

- **본문**: Stage; 1 – Single Server; 2 – Separate DB; 3 – Load Balancer + Horizontal Scale; 4 – Caching + CDN; 5 – Async + Queues; 6 – Microservices + CQRS; 7 – Multi-region + Sharding

#### 54. Security Words 101

- **기존**: MFA
- **독립**: SSO; SIEM; EDR; XDR; DLP; SAST; DAST; CSPM; CIEM
- **본문**: MIM/PAM; PAW; AADIS; DIAD; LAPS/SLAM; IAM; SSPR; ATA; PADS; IR&R; ATP; OMS; ETD; SCEP; AIP; AD RMS; WIP; IRM; SDL; MSRA; DIF; OAWSS; OAADS; ESAE; SCCM; EMS; SCOM/ACS; GRC; SOC

#### 55. SLA, SLO, and SLI

- **독립**: SLA; SLO; SLI

#### 56. Slowly Changing Dimensions (SCD)

- **독립**: SCD Type 2
- **본문**: Type; SCD Type 0; SCD Type 1; SCD Type 3

#### 57. Software Defined Networking (SDN)

- **본문**: Northbound vs Southbound; Application layer - routing, load balancing, etc; Control layer - SDN controller; Infrastructure layer - physical switches, data plane; Network Devices; Controller; Southbound Interface; SDN Switches; Network Devices; Northbound Interface; SDN Applications
- **자산**: mermaid

#### 58. Space-Based Architecture vs Cell-Based Architecture

- **독립**: Space-Based Architecture; Cell-based architecture

#### 59. SSG: Static site generator list

- **독립**: SSG: Static site generator list

#### 60. SSO (Single Sign-On)

- **독립**: OAuth 2.0; OpenID Connect (OIDC); SAML
- **본문**: SSO workflow; Types of SSO; Protocol; Some other Types of SSO
- **그룹**: SSO workflow, Types of SSO, SSO Implementations

#### 61. Web Auth History

- **본문**: Core idea; Period; ~2000s; ~2010s; Late 2010s; ~2020s; Current; Current browser boundary; Security boundary

#### 62. Star Schema

- **기존**: Star Schema

#### 63. System Design Napkin Math

- **본문**: Napkin math; Key terms; Capacity question; Average traffic; Peak traffic; Application servers; Database reads; Storage; Egress bandwidth; Measurement; Seconds per day; 1 million requests per day; Typical database row; JSON API response; Memory read; SSD random read; Same-datacenter round trip; Cross-ocean round trip; Starting assumptions; Estimation steps; Working rule
- **그룹**: Core formulas; Useful constants

#### 64. System Design Patterns 101

- **기존**: Vertical Scaling; Horizontal Scaling; Load Balancing; Consistent Hashing; Replication; CDN; Message Queue; Pub/Sub; Event Sourcing; CAP Theorem; ACID; Bloom Filter; HyperLogLog; Count-Min Sketch; Merkle Tree
- **독립**: Cache-Aside; Write-Through; Write-Back; Write-Around; CQRS; Saga; Transactional Outbox; Circuit Breaker; Bulkhead; Idempotency Keys; Backpressure; PACELC; BASE; Quorum (R + W > N); Two-Phase Commit (2PC) vs Saga; Distributed Locks / Leases; Polyglot Persistence; API Gateway; BFF (Backend-for-Frontend); Sidecar; Strangler Fig; Anti-Corruption Layer (ACL); A/B Testing; Feature Flags; Distributed Traces; Chaos Engineering
- **본문**: Sharding / Partitioning; Eviction policies; Retry + Exponential Backoff + Jitter; Timeouts & Deadlines; Rate Limiting & Throttling; Consensus (Raft / Paxos); OLTP vs OLAP; Read Replicas; Materialized Views; Write-Ahead Log (WAL); Indexing; Monolith → Microservices; Blue/Green; Canary Release; Rolling Deployment; Shadow Traffic; Metrics; Logs; SLI / SLO / SLA + Error Budget; Health Endpoint Monitoring
- **그룹**: Scalability & Traffic Distribution; Caching; Asynchronous & Event-Driven; Reliability & Resilience; Consistency & Coordination; Data Storage Patterns; Service Architecture; Probabilistic & Approximate Structures; Deployment & Delivery; Observability & Operations

#### 65. System Design Terminology 101

- **기존**: Event-Driven Architecture; IP Address; OSI Model; Scalability; Load Balancer; Rate Limiting; Database; ACID; Replication; Denormalization; Consistent Hashing; Data Compression; Query Optimization; Time Series Database; Vector Database; CAP Theorem; Paxos; Raft; Leader Election; Gossip Protocol; Clock Synchronization; Vector Clocks; Idempotency; Event Sourcing; Bloom Filter; LSM Tree (Log-Structured Merge Tree); Merkle Tree; HyperLogLog; MapReduce
- **독립**: WebSockets; WebRTC (Web Real-Time Communication); Server-Sent Events (SSE); GraphQL; API Gateway; BASE; PACELC Theorem; Quorum; Two-Phase Commit (2PC); Three-Phase Commit (3PC); Change Data Capture (CDC); CQRS (Command Query Responsibility Segregation); Circuit Breaker Pattern; Service Mesh; Service Discovery; Observability; Distributed Tracing; JWT (JSON Web Token); Single Sign-On (SSO); ETL Pipelines (Extract, Transform, Load); Erasure Coding
- **본문**: Client-Server Architecture; Monolithic Architecture; Microservices Architecture; Serverless Architecture; DNS (Domain Name System); HTTP/HTTPS; TCP vs UDP; TLS/SSL; Long Polling; Webhooks; API (Application Programming Interface); REST API; Latency; Throughput; Bandwidth; CDN (Content Delivery Network); Caching; Cache Invalidation; Cache Eviction Policies; Distributed Cache; Cache Stampede; Cache Warming; Proxy / Reverse Proxy; DNS Load Balancing; Anycast Routing; SQL vs NoSQL; Database Indexing; Sharding (Horizontal Partitioning); Vertical Partitioning; Blob / Object Storage; Block vs File vs Object Storage; Distributed File Systems; Connection Pooling; Materialized Views; Full-Text Search Engine; Consistency Models; Network Partitions; Split-Brain Problem; Consensus Algorithms; Heartbeats; Logical Clocks; Lamport Timestamps; Distributed Transactions; SAGA Pattern; Outbox Pattern; Delivery Semantics; Message Queues; Pub/Sub (Publish-Subscribe); Synchronous vs Asynchronous Communication; Bulkhead Pattern; Strangler Fig Pattern; Backend for Frontend (BFF); Sidecar Pattern; Logging; Metrics; Correlation IDs; Authentication vs Authorization; Session-based vs Token-based Auth; OAuth / OAuth2 / OpenID Connect; Role-Based Access Control (RBAC); Secrets Management; Availability; Reliability; Single Point of Failure (SPOF); High Availability vs Fault Tolerance; B-trees / B+ trees; Checksums; Batch vs Stream Processing
- **그룹**: Foundations & Architecture; Networking & Communication Protocols; APIs; Scalability & Performance; Data & Databases; Distributed Systems Theory; Messaging & Integration; Design Patterns for Distributed Systems; Observability; Security & Authentication; Availability & Reliability; Data Structures (System Design Context); Data Processing

#### 66. Systolic Array in TPU

- **독립**: Systolic Array in TPU

#### 67. Test-Driven Development

- **기존**: Test-Driven Development; TDD
- **본문**: F.I.R.S.T; DAMP; BDD; DRY; Exploratory Testing; Smoke Testing; Alpha/Beta Testing

#### 68. Top 20 System Design Concepts

- **자산**: files/images/top20-system-design-concepts.png

#### 69. Top Leader Election Algorithms in Distributed Databases

- **기존**: Quadtree; Consistent Hashing; Leaky Bucket; Token Bucket; Trie; Raft; Paxos
- **독립**: Geohash; Rsync
- **본문**: Algorithm

#### 70. Transfer Learning, Fine-tuning, Multitask Learning and Federated Learning

- **자산**: files/images/ml-learning-types.png

#### 71. Web Services and APIs (SOAP, RestAPI, GraphQL, gRPC and Kafka)

- **기존**: REST; Kafka
- **독립**: SOAP; GraphQL; gRPC

#### 72. Windows UI Development Frameworks

- **독립**: PE32; CLR header (CLI header); IL / CIL
- **본문**: Windows UI Development Frameworks; UWP 'Universal Windows Platform Supports only Windows'; WinUI 3 'Windows UI Library 3 Supports only Windows'; .NET MAUI 'Multi-platform App UI Cross-platform support: not support Linux'; WPF 'Windows Presentation Foundation Supports only Windows'; Windows Forms 'Older framework Supports only Windows'; Uno Platform 'Cross-platform apps Cross-platform support incl. WebAssembly'; Win32 MFC 'Microsoft Foundation Classes Supports only Windows'; PWA 'Progressive Web Apps Cross-platform support'; React Native for Windows 'Cross-platform mobile framework Cross-platform support'; Blazor Hybrid 'Web UI with native capabilities Cross-platform support'; Legend: Blue Background: Cross-platform support Purple Background: Supports only Windows Green Background: Web app frameworks; .NET metadata
- **자산**: mermaid

#### 73. Zanzibar

- **독립**: Zanzibar
- **본문**: Tuple-based approach; Zookie; Configuration language; Leopard; Spanner; External consistency; Open-source adoptions

## 후속 준비와 미확정 사항

- 우선 준비: 원문 자산 12개 이미지와 4개 Mermaid의 내용·권리 확인, 사용자 지정 주제의 원문·공식 자료 조사, 기존 항목과 원문 내용의 실제 차이 대조.
- `NAT`·`.NET metadata`·`Ontology`의 기존/후보 연결은 범위와 의미를 명시한 비교용이다. 기존 ID가 있다는 이유로 동일 대상으로 확정하지 않는다.
- 모델 가중치 직접 수정과 e-means는 카드의 약어나 설명만으로 정식 표제어를 확정하지 않는다. XSA는 사용자 제공 정식 명칭 Exclusive Self-Attention으로 기록한다.
- 원문에서 빠진 사용자 지정 주제의 `occurrences`는 빈 배열이다. 원문 줄 번호를 추정해 채우지 않았다.
- 정본 `data/entries.jsonl`은 변경하지 않았다. 두 언어 항목 작성, 사실 조사, 출처 권리 및 사람의 승인 절차는 이 목록 이후에 진행한다.

## 기존 항목 보강 후보 (집필 에이전트 보고)

새 항목을 쓰는 동안 기존 정본에서 빠졌다고 보고된 내용이다. 정본은 고치지 않았으며, 사실 확인 뒤 별도 보강한다.

| 기존 항목 | 보강할 내용 |
|---|---|
| `CS-H01286` 테스트 주도 개발 | F.I.R.S.T, DAMP, BDD, DRY와의 관계 |
| `CS-H01119` Java | PECS (생산자 extends, 소비자 super) |
| `CS-H01108` 멱등성 | 백필과의 비교 |
| `CS-F05` 데이터 압축 | 압축·해제의 CPU·지연 비용 |
| `CS-N0114` 맵리듀스 | 현대 범용 배치·스트림 엔진과의 직접 비교 |
| `CS-H01125` Apache Kafka | 전달 의미와 정확히 한 번 처리의 조건 |
| `CS-H01180` 정규화(데이터베이스) | BCNF 판정 조건 |

## 작성 결과 (2026-12-16)

- 배치 135–149로 한국어·영문 226쌍(중항목과 독립 항목)을 새로 썼다. 표제어는 1,273개, 정본은 2,546항목이다. 모든 항목은 `draft` 상태이며 사람의 검토와 승인이 남아 있다.
- 같은 개념이 용어집의 여러 절에 있어서 생긴 배치 간 중복 19쌍은 더 풍부한 항목 하나로 합쳤다. 정본과 같은 대상인 OAuth(`CS-N0081`), 쿼럼(`CS-N0138`), 슬라이딩 윈도(`ALGO-N0276`)는 새로 만들지 않고 연결했다. `H01182`는 OAuth 2.0 후보였으나 정본에 `OAuth`가 이미 있었다.
- 일부 항목은 권장 분량보다 짧다. 확인하지 못한 사실(Universal Verifiers의 세부, AADIS·DIAD·PADS의 공식 약어, 원문 이미지의 이용 권리)은 본문에 쓰지 않았다.


- 표제어에는 101, 20처럼 원문 제목의 숫자 장식을 넣지 않는다. 한국어로 정착한 용어가 없거나 영어가 더 흔히 쓰이는 개념(예: Cache-aside, SIEM, CQRS, Bounded context)은 한국어판에서도 영어를 표제어로 쓰고, 한국어 이름은 별칭에 둔다.
