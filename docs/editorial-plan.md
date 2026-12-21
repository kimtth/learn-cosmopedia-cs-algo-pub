# 소프트웨어 알고리즘·컴퓨터공학 사전 편찬 계획

2026-12-14 · 범위 검토안

독자가 **어떤 문제를 왜 이런 방법으로 해결하는지** 이해하고, 비슷한 방법 중 무엇을 선택할지 판단할 수 있게 한다.
알고리즘과 컴퓨터공학 용어를 함께 다룬다. 예를 들어 ‘이진 탐색’을 찾은 독자는 왜 정렬이 필요한지,
‘배열’을 찾은 독자는 왜 중간 항목을 바로 읽을 수 있는지 배울 수 있어야 한다.

기존 `ALGO`와 `CS` 두 모듈을 활용하는 안이다. 아래 분야와 시범 목록은 수록 승인 목록이 아니다.
첫 판의 규모와 제외 분야는 후보를 대조한 뒤 결정한다. [편집 규칙](editorial-rules.md)은 모든 단계에 적용한다.

### 현재 표제어 선정 기준 (2026-12-14)

[표제어 엑셀](headwords/headword-candidates.xlsx)과 [선정 목록](headwords/headword-selection.jsonl)에 두 가지 후보 범위를 확정했다. 핵심형은 포괄형에 포함되며, 두 수를 합산하지 않는다.

| 시트 | 규모 | 선정 기준 |
|---|---:|---|
| 포괄형 | 4,966개 | 단일 출처의 전문 용어도 남긴다. 명시적 참조어와 확인한 표기 변형을 묶고, 영상 분할과 메모리 분할처럼 뜻이 다른 표기는 나눈다. |
| 핵심형 | 286개 | 알고리즘 66개, 컴퓨터공학 220개에 한국어 표제어와 분야를 지정했다. 시범 12개, 대표 기술 16개, 복수 출처 190개, 분야 기본 68개다. |
| 전체 후보 | 5,833건 | 29개 출처의 [수집 기록](headwords/headword-candidates.jsonl)이다. 불완전한 이름 1건, 도서명 1건, 학회명 2건은 보류했다. |

`후보 ID`로 두 시트를 연결한다. `자료 번호`는 수집 기록의 1부터 시작하는 줄 번호다. 원자료를 정렬한 뒤에도 엑셀의 `번호`로 찾는다. `다른 표기·참조어`는 원문 대조용이며 그대로 별칭으로 승인하지 않는다. 복수 출처는 서로 다른 자료에서 이름이 확인됐다는 뜻이지 본문 교차 검증을 마쳤다는 뜻은 아니다.

### 중요도 재평가에 따른 확장 (2026-12-15)

핵심형 286개가 가장 기초적인 용어에 치우쳐 있어 범위를 넓혔다. 위키백과 WikiProject Computer science·Computing의 Top·High 중요도 목록, 학부 교과 범위와 실무 사용 빈도를 기준으로 647개를 더했다(CS 436, ALGO 211). 선정 목록의 `basis`는 `중요도 재평가`다.

- CS에 네트워크, 보안·암호 분야를 새로 두고 계산 이론, 운영체제, DB 내부 구조, 프로그래밍 언어, 딥러닝·LLM, 고급 자료구조와 대표 문제를 보강했다.
- ALGO는 주요 알고리즘을 대폭 늘렸다. 정렬·탐색 변형, 유량·매칭·강연결 요소, 문자열 정렬과 압축, 수치·암호, 분산 시스템, 기계 학습, 계산 기하·그래픽스를 포함한다. 같은 문제의 일반 항목과 대표 해법은 나누어 싣는다(예: 볼록 껍질 / 그레이엄 스캔).
- 후보 수집 기록에 없던 293개는 `N0001`부터 새 후보 ID를 붙였다. 한국어 표제어는 집필 때 한국어 덤프와 교재 용례로 정한다.

[표제어 엑셀](headwords/headword-candidates.xlsx)의 `첫판 작업` 시트는 현재 집필 범위 1,273개(핵심형 286 + 중요도 재평가 647 + 분야 개관 8 + 참고문헌 보충 106 + 소프트웨어 아키텍트 용어집 226)의 묶음 번호, 작업 단계, 분야 개관 여부, 한국어판·영문판 ID를 보여 준다. 핵심형·포괄형과는 별도의 목록이며, 작업 단계는 시트 제목의 날짜 기준이다. 참고문헌에서 109개를 골랐고, 기존 항목과 중복되는 혼동 행렬·정밀도와 재현율·교차 엔트로피 3개는 기존 항목을 남기고 새 항목을 빼 106개를 더했다.

**Algorithm (Tamnd)는 보조자료로만 사용한다.** 다른 출처에서 선정한 후보의 설명과 변형을 대조할 때 참고한다. Tamnd만으로 후보를 추가하거나 수록 범위를 넓히지 않는다. 13,085건은 `Tamnd 보조자료` 시트와 [별도 색인](tamnd-reference.jsonl)에 보존한다.

### 참고문헌에서 표제어 발굴

Skiena의 [The Algorithm Design Manual 제3판](https://doi.org/10.1007/978-3-030-54256-6)과 [The Data Science Design Manual](https://doi.org/10.1007/978-3-319-55444-0), Imran Ahmad의 [50 Algorithms Every Programmer Should Know 제2판](https://www.oreilly.com/library/view/50-algorithms-every/9781803247762/)(Packt, 2023, ISBN 978-1-80324-776-2), 아래 전문서 16종을 표제어 출처로 사용한다. `Skiena 참고 문헌` 시트에는 Skiena 두 책의 장별 DOI를 남겼다. 세 책에 실린 일반적이고 널리 알려진 알고리즘은 반드시 수록한다. 목차를 그대로 세지 않고 개별 문제·개념·절차를 뽑는다.

참고문헌 보충 106개는 Skiena 두 권과 *50 Algorithms*의 목차·색인에서 골라 새 배치 100–127에 반영했다. Kao에서 따로 고른 배치 128–134는 선정 기준을 확정하지 않아 취소했다.

대표 기술은 독립 표제어로 다룬다.
예를 들어 PostgreSQL과 관계형 데이터베이스, Apache Spark와 분산 처리는 각각 구별한다.

- 기본 자료(`pool=1`, 4,445건): 전문서 658건, List of algorithms 887건, Refactoring.Guru 22건, Devpedia 431건, Data Engineering Wiki 132건, NIST DADS 1,306건, [컴퓨터과학 용어집](https://en.wikipedia.org/wiki/Glossary_of_computer_science) 301건, [Skiena의 문제 목록](https://www.algorist.com/algorist.html) 75건, Ming-Yang Kao 편 [Encyclopedia of Algorithms 제2판](https://doi.org/10.1007/978-1-4939-2864-4)의 [항목별 서지](https://api.crossref.org/works?filter=isbn:9781493928644&rows=1000) 633건.
- 확장 자료(`pool=2`, 1,388건): 전문서 572건, [인공지능](https://en.wikipedia.org/wiki/Glossary_of_artificial_intelligence) 399건, [그래픽스](https://en.wikipedia.org/wiki/Glossary_of_computer_graphics) 267건, [하드웨어](https://en.wikipedia.org/wiki/Glossary_of_computer_hardware_terms) 150건. `pool`은 수집 범위이며 핵심형·포괄형 구분과 다르다.
- `source`, `area`, `name`, `url`은 출처, 분류, 표기, 참조 위치다. `review`는 대표 기술 우선 검토 표시다. `key`는 NIST의 명시적 참조 대상(`see`) 또는 이름의 유니코드 조합과 대소문자를 통일한 비교값이다. 같은 키라도 자동 병합하지 않는다.
- 프로젝트에서 고정 덤프를 찾지 못해 이번 후보 발굴에는 공개 웹 색인을 사용했다. Enterprise API는 사용하지 않았다. 알고리즘 목록은 목록 항목별 첫 문서 링크를 추출해 설명용 링크가 섞이거나 링크 없는 이름이 빠질 수 있다. 분야별 재검토와 한국어 표제어 선정은 남아 있다.

## 1. 어떤 자료를 어디에 쓸 것인가

### 표제어 발굴

전문서와 아래 자료에서 원어명, 약어, 분류 경로, 개별 문서 주소를 모은다. 이어서 전문 색인과 대조한다.
목록에 실렸다는 사실은 후보를 제안하는 이유이지 본문의 정확성을 보장하는 근거가 아니다.

| 자료 | 찾을 내용 | 대조할 때 주의할 점 |
|---|---|---|
| [List of algorithms](https://en.wikipedia.org/wiki/List_of_algorithms) · [Wikiwand](https://www.wikiwand.com/en/List_of_algorithms) | 분야별 알고리즘, 문제, 변형 이름 | 위키백과 원문과 그 보기를 한 출처로 센다. 목록의 분류명과 개별 알고리즘을 구분한다. |
| [Refactoring.Guru 디자인 패턴](https://refactoring.guru/ko/design-patterns/catalog) | 생성·구조·행동 패턴, 한영 명칭, 비교 대상 | 설계 패턴과 그 패턴으로 교체할 수 있는 알고리즘을 분리한다. |
| [Devpedia](https://devpedia.dev/) | 개발 현장의 약어, 웹·운영 용어, 제품명 | 약어의 뜻과 제품별 동작은 공식 문서에서 다시 확인한다. |
| [Data Engineering Wiki](https://dataengineering.wiki/Index) | 데이터 수집·변환·저장·처리 개념과 도구 | 개념, 도구, 사용 안내를 나눈다. 특정 도구의 동작을 일반 정의로 쓰지 않는다. |
| [NIST 알고리즘·자료구조 사전](https://xlinux.nist.gov/dads/) | [분야](https://xlinux.nist.gov/dads/termsArea.html)·[유형](https://xlinux.nist.gov/dads/termsType.html)별 용어, 동의어와 상하 관계 | 운영체제·분산 분야는 별도로 보완한다. |
| [Stony Brook Algorithm Repository](https://www.algorist.com/algorist.html) · [CP-Algorithms](https://cp-algorithms.com/) | 같은 문제의 대안, 특수 입력에 쓰는 변형 | 특정 구현의 제약과 알고리즘 자체의 조건을 나눈다. |
| [CS2023 지식 영역](https://csed.acm.org/knowledge-areas/) | 컴퓨터공학 전반에서 빠진 분야 | 교육과정의 분류를 누락 점검에 쓴다. 강의 제목을 그대로 표제어로 삼지 않는다. |

### 분야별 집필 참고문헌

아래 교재의 공개 색인, 목차, 본문, 저자 강의 자료와 출판사 소개에서 직접 후보를 뽑는다. 공개된 자료의 범위는 책마다 다르므로 전권 본문을 조사한 것으로 간주하지 않는다. **책 제목이나 목차만으로 본문의 사실을 확정하지 않는다.** 집필할 때 실제로 읽은 판본과 해당 절·쪽을 기록한다.

#### 알고리즘과 자료구조

| 참고문헌 | 먼저 볼 부분 | 사전에서 확인할 질문 |
|---|---|---|
| Donald E. Knuth, [The Art of Computer Programming](https://www-cs-faculty.stanford.edu/~knuth/taocp.html), 제3권 *Sorting and Searching*, 2판 | 5장 정렬, 6장 탐색 | 같은 정렬에서도 비교 횟수와 자료 이동 횟수가 어떻게 다른가? |
| Jon Kleinberg·Éva Tardos, [Algorithm Design](https://www.cs.princeton.edu/~wayne/kleinberg-tardos/) | 4장 탐욕법, 6장 동적 계획법 | 겹치지 않는 일정을 최대한 많이 고를 때와 보상 합계를 최대화할 때 왜 다른 방법이 필요한가? |
| Robert Sedgewick·Kevin Wayne, [Algorithms, 4판](https://algs4.cs.princeton.edu/) | [2장 정렬](https://algs4.cs.princeton.edu/20sorting/), [5장 문자열](https://algs4.cs.princeton.edu/50strings/) | 키의 비교 비용과 문자별 접근 비용이 알고리즘 선택에 어떤 영향을 주는가? |
| Tim Roughgarden, [Algorithms Illuminated, 합본판](https://www.algorithmsilluminated.org/), 2022 | 2부 그래프·자료구조, 4부 계산하기 어려운 문제 | 최단 경로 알고리즘을 선택할 때 간선 가중치와 자료구조가 왜 중요한가? |
| David P. Williamson·David B. Shmoys, [The Design of Approximation Algorithms](https://www.designofapproxalgs.com/), 2011 | 정점 덮개, 집합 덮개, 근사비 분석 | 좋은 답을 자주 찾는 경험적 방법과 최적해 대비 오차를 보장하는 방법을 어떻게 구별하는가? |
| Pat Morin, [Open Data Structures, Java판 0.1G](https://opendatastructures.org/ods-java/) | 2~5장 배열 기반 리스트·연결 리스트·스킵 리스트·해시 테이블 | 삽입 위치를 찾는 비용과 그 위치에 값을 넣는 비용을 어떻게 나누는가? |
| Aditya Y. Bhargava, [Grokking Algorithms, 2판](https://www.manning.com/books/grokking-algorithms-second-edition) | 이진 탐색, 재귀, 너비 우선 탐색 | 초심자가 매 단계에서 버린 후보와 남은 후보를 구별할 수 있는가? 예시와 그림은 새로 만든다. |

#### 소프트웨어 설계와 시스템

| 참고문헌 | 먼저 볼 부분 | 사전에서 확인할 질문 |
|---|---|---|
| Erich Gamma·Richard Helm·Ralph Johnson·John Vlissides, [Design Patterns: Elements of Reusable Object-Oriented Software](https://www.informit.com/store/design-patterns-elements-of-reusable-object-oriented-9780201633610) | 5장 Strategy, State, Template Method | 정렬 방법을 바꾸는 설계와 객체 상태에 따라 동작이 바뀌는 설계는 무엇이 다른가? |
| Robert Nystrom, [Crafting Interpreters](https://craftinginterpreters.com/contents.html), 2021 | 4~6장 어휘 분석·표현식·파싱, 14~15장 바이트코드·가상 머신 | 한 줄의 소스 코드가 토큰과 구문 트리를 거쳐 어떤 형태로 실행되는가? |
| Remzi H. Arpaci-Dusseau·Andrea C. Arpaci-Dusseau, [Operating Systems: Three Easy Pieces, 1.10](https://pages.cs.wisc.edu/~remzi/OSTEP/) | 7~8장 스케줄링, 22장 페이지 교체 정책 | 같은 접근 순서에서도 FIFO와 LRU가 다른 페이지를 내보내는 이유는 무엇인가? |
| Abraham Silberschatz·Henry F. Korth·S. Sudarshan, [Database System Concepts, 7판](https://www.db-book.com/) | 14장 인덱스, 15~16장 질의 처리·최적화, 17장 트랜잭션 | 같은 질의라도 전체 스캔과 인덱스 탐색의 비용이 언제 역전되는가? |
| Maarten van Steen·Andrew S. Tanenbaum, [Distributed Systems, 4판 4.03](https://www.distributed-systems.net/index.php/books/ds4/) | 6~8장 조정·복제·장애 허용 | 복제본을 만드는 일과 여러 노드가 하나의 값에 합의하는 일은 어떻게 다른가? |
| Martin Kleppmann, [Designing Data-Intensive Applications, 1판](https://dataintensive.net/), 2017 | 10장 일괄 처리, 11장 스트림 처리 | 주문이 늦게 도착하거나 두 번 전달될 때 매출 집계는 어떻게 달라지는가? |

#### 데이터 과학과 인공지능

| 참고문헌 | 먼저 볼 부분 | 사전에서 확인할 질문 |
|---|---|---|
| Gareth James·Daniela Witten·Trevor Hastie·Robert Tibshirani·Jonathan Taylor, [An Introduction to Statistical Learning with Applications in Python](https://www.statlearning.com/), 2023 | 5장 재표집, 8장 트리 기반 방법, 12장 비지도 학습 | 훈련 오차와 예측 오차, 분류와 군집화를 어떤 예로 구별할 수 있는가? |
| Ian Goodfellow·Yoshua Bengio·Aaron Courville, [Deep Learning](https://www.deeplearningbook.org/), 2016 | 6장 순전파 신경망, 8장 최적화 | 역전파로 기울기를 계산하는 단계와 그 값으로 가중치를 갱신하는 단계는 왜 별개인가? |
| Daniel Jurafsky·James H. Martin, [Speech and Language Processing, 3판 초안](https://web.stanford.edu/~jurafsky/slp3/), 2026-08-19 공개본 | 토큰화, 트랜스포머, 디코딩 | 같은 모델에서 다음 토큰을 선택하는 방식만 바꾸면 결과가 왜 달라지는가? 초안은 장 번호와 공개일을 함께 기록한다. |

### 사실 검증과 설명 설계

[편집 규칙](editorial-rules.md#출처-접근-순서)에 따라 조사하고, 남은 쟁점은 아래 자료에서 확인한다.
자료에 접근하지 못하면 그 사실과 대체 근거를 기록한다.

| 확인할 질문 | 사용할 자료 | 기록할 근거 |
|---|---|---|
| 어떤 조건에서 답이 맞는가? | [MIT 6.006 강의록](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/pages/lecture-notes/), [Jeff Erickson의 Algorithms](https://jeffe.cs.illinois.edu/teaching/algorithms/), 원 논문 | 가정, 정리·증명 위치, 조건을 어겼을 때의 반례 |
| 무엇을 얼마나 쓰는가? | [Princeton 성능 비교표](https://algs4.cs.princeton.edu/cheatsheet/), [Open Data Structures](https://opendatastructures.org/) | 입력 크기, 연산 단위, 자료구조, 최악·평균·기대·분할상환 비용, 추가 공간 |
| 표준과 구현은 어떻게 다른가? | [RFC Editor](https://www.rfc-editor.org/), [Python 표준 라이브러리](https://docs.python.org/ko/3/library/), [PostgreSQL 문서](https://www.postgresql.org/docs/) | 표준 번호와 절, 제품 버전, 반환값·예외·제약 |
| 같은 개념을 한국어로 어떻게 찾는가? | [TTA 정보통신용어사전](https://terms.tta.or.kr/), [MDN 용어 사전](https://developer.mozilla.org/ko/docs/Glossary), [CNCF 용어집](https://glossary.cncf.io/ko/) | 권장 표기, 현장 용례, 영문 원어와 약어의 문맥 |
| 어떤 예가 이해를 돕는가? | [CS Unplugged](https://www.csunplugged.org/en/topics/searching-algorithms/), [VisuAlgo](https://visualgo.net/en/sorting) | 어떤 상태 변화를 보여 줄지 정한다. 숫자·문장·그림·의사 코드는 직접 만든다. |

수치가 다르면 먼저 비교 횟수와 실행 시간, 입력 분포, 구현과 판본이 같은지 확인한다.
예컨대 배열에서 **삽입 위치를 찾는 비용**과 **원소를 밀어 넣는 비용**은 별개다.
이 구분은 [Python의 bisect 문서](https://docs.python.org/ko/3/library/bisect.html)에서 확인하고, 일반적인 탐색 정의는
[NIST의 binary search 항목](https://xlinux.nist.gov/dads/HTML/binarySearch.html)과 대조한다.
조건을 맞춰도 결론이 다르면 논쟁 중인 문장을 보류한다.

위 링크는 조사할 자료 목록이다. 실제로 사용한 개별 문서만 `data\sources.jsonl`에 등록한다.
출처 ID, 제목, 발행처, 판본·문서 위치, 확인일, 이용 조건을 남긴다. 문장과 근거 절·쪽의 대응은
`sources\private`에 기록한다. 열람·대량 수집·재배포 권한을 구분하고 본문, 코드, 그림의 조건을 따로 확인한다.

## 2. 분류와 중복 판정

**모듈은 항목이 답하는 질문으로, 세부 분야는 주된 용도로 정한다.** 한 개념에는 대표 항목을 하나만 둔다.
다른 용도와 관련 분야는 후보표에 기록한다. 아래 세부 분야는 편집용이며 새 모듈이나 JSONL 필드가 아니다.
가나다순·알파벳순 배열과 주제 분류도 구분한다.

| 모듈 | 판정 질문 | 세부 분야와 후보 예 |
|---|---|---|
| ALGO | 값을 어떻게 찾고 순서를 정하는가? | 탐색·정렬·선택: 이진 탐색, 병합 정렬, 퀵셀렉트 |
| ALGO | 연결된 대상에서 무엇을 방문하거나 최소화하는가? | 그래프·경로·흐름: 너비 우선 탐색, 다익스트라 알고리즘 |
| ALGO | 글자나 데이터를 어떻게 대조·변환하는가? | 문자열·압축: KMP 문자열 검색, 허프만 부호화 |
| ALGO | 수치나 도형 문제를 어떻게 계산하는가? | 수치 계산·정수론·기하·최적화: 이분법, 유클리드 알고리즘, 그레이엄 스캔 |
| ALGO | 시스템이나 학습 과정에서 어떤 절차로 결정하는가? | 자원 관리·분산·학습: LRU 교체 알고리즘, 라프트 합의 알고리즘, k-평균 군집화 |
| CS | 무엇을 저장하고 어떤 연산을 할 수 있는가? | 자료구조·계산 이론·수학 기초: 배열, 큐, 그래프, 시간 복잡도 |
| CS | 프로그램과 컴퓨터는 어떻게 작동하는가? | 언어·컴파일러·컴퓨터 구조·운영체제: 타입, 캐시, 가상 메모리 |
| CS | 소프트웨어를 어떻게 구성하고 유지하는가? | 개발 기초·설계 패턴·테스트: API, 전략 패턴, 단위 테스트 |
| CS | 데이터를 어떻게 관리하고 주고받는가? | 데이터베이스·데이터 공학·네트워크·분산 시스템: 트랜잭션, ETL, 스트림 처리, 합의 |
| CS | 어떤 응용 개념과 제약이 있는가? | 인공지능·그래픽스·사용자 인터페이스·플랫폼: 과적합, 픽셀, 접근성 |

CS2023의 17개 영역별로 후보 수와 대표 항목을 대조한다. 보안, 사회·윤리·전문직 등 위 표에서 독립 행이 없는 영역도
점검표에 남긴다. 후보가 없으면 ‘미조사’, ‘추가 조사 필요’, ‘범위 밖으로 승인’ 중 어느 경우인지 구분한다.

### 경계 사례

| 후보 | 판정 | 이유 |
|---|---|---|
| 너비 우선 탐색 / breadth-first search / BFS | ALGO 한 항목 | 같은 절차다. 영문명은 `foreign`, 약어는 `aliases`에 둔다. |
| 최단 경로 문제 / 다익스트라 알고리즘 | CS / ALGO | 구할 답과 답을 구하는 절차는 다르다. |
| 분할 정복 / 병합 정렬 | CS / ALGO | 여러 알고리즘에 쓰는 설계 원리와 구체적인 절차를 나눈다. |
| 전략 패턴 / 정렬 알고리즘 | CS / ALGO | 방법을 교체할 수 있게 하는 구조와 실제 정렬 절차를 나눈다. |
| 힙(자료구조) / 힙(메모리 영역) | CS 두 항목 | 이름은 같지만 대상이 다르므로 구분어를 붙인다. |
| 이진 탐색 / `bisect_left` | 일반 항목과 구현 예 | 반환 목적이 다르므로 별칭으로 합치지 않는다. 함수 단독 수록 여부는 따로 심사한다. |

변형은 입력 조건, 결과 보장, 핵심 절차나 비용의 차이가 독자의 선택을 바꾸면 별도 항목으로 제안한다.
표기만 다르면 별칭으로 처리한다. 제품·프레임워크는 일반 개념과 구별할 독립적인 설명이 있는지 검토한다.
같은 대상인지 불분명하면 합치지 않고 보류 사유를 남긴다.

## 3. 작업 순서와 완료 기준

| 단계 | 수행할 일 | 산출물과 다음 단계로 넘어갈 조건 |
|---|---|---|
| 1. 범위 선정 | 전문서와 분야별 자료에서 후보를 뽑고 CS2023과 대조한다. | 분야별 후보표와 누락 목록. 출처와 선정 이유를 추적할 수 있다. |
| 2. 범위 확정 | 첫 판의 분야, 제품·도구의 수록 깊이, 시범 묶음과 보류 범위를 검토받는다. | 사용자와 합의한 범위표. 미결 사항은 승인 목록과 분리한다. |
| 3. 대응 방안 | 승인 범위의 후보를 기존 정본과 대조하고 개념별로 묶는다. | 각 후보에 신규·기존 보강·별칭·제외·보류 중 하나와 이유를 기록한다. |
| 4. 조사 | 정의, 조건, 비교 대상, 반례와 이용 조건을 확인한다. | 문장별 근거표와 출처 목록. 확인되지 않은 주장은 원고에서 뺀다. |
| 5. 시범 집필 | 아래 묶음으로 설명, 단계별 그림, 비교표를 작성한다. | `review_status="draft"`인 정본과 검토용 PDF. 예시를 손으로 따라가면 설명과 결과가 일치한다. |
| 6. 확대 집필 | 시범 검토에서 고친 기준을 적용해 기초 개념 → 대표 절차 → 변형·응용 순으로 확장한다. | 묶음마다 분야별 누락, 중복, 미연결 항목, 보류 건과 사유를 갱신한다. |
| 7. 출판·개정 | 사실·권리·문구 중복과 지면을 사람이 검토한다. | 승인된 입력만 출판한다. 표준 개정, 정오표, 구현 변경이 생기면 해당 근거를 쓰는 항목을 다시 검토한다. |

후보표에는 원문 표기, 출처별 위치, 한국어 후보명, 모듈·분야, 동일 대상 여부, 판정 이유, 연결할 정본 ID를 둔다.
**출처별 이름 수와 중복을 제거한 개념 수를 따로 집계한다.** 한 항목이 여러 목록에 나타나도 수록 수는 하나다.
총수와 일정은 시범 집필에서 확인한 항목당 조사·검토 시간과 실제 지면 분량을 기준으로 산정한다.

## 4. 첫 시범 집필안

서로 연결되는 네 묶음, 12개 후보로 시작하는 안이다. 각 묶음에서 한 가지 질문에 답하도록 예를 공유한다.

| 질문 | CS 후보 | ALGO 후보 | 독자가 직접 확인할 변화 |
|---|---|---|---|
| 번호표를 빨리 찾으려면? | 배열 | 순차 탐색, 이진 탐색 | 같은 번호를 찾을 때 확인한 칸과 남은 범위 |
| 자리가 부족하면 무엇을 뺄까? | 캐시 | LRU 교체, FIFO 교체 | 같은 접근 순서에서 교체되는 항목의 차이 |
| 정렬 방법만 바꾸려면? | 전략 패턴 | 삽입 정렬, 병합 정렬 | 같은 입력과 결과, 서로 다른 중간 과정 |
| 매출을 언제 집계할까? | 데이터 파이프라인, 일괄 처리, 스트림 처리 | — | 같은 주문 세 건이 집계에 반영되는 시점 |

**시범 예시 설계 — 번호표 12 찾기.** 작은 순서대로 놓인 카드 `2, 4, 6, 8, 10, 12, 14`를 쓴다.
순차 탐색은 왼쪽부터 `2, 4, 6, 8, 10, 12` 여섯 장을 확인한다. 이진 탐색은 가운데 `8`을 보고
왼쪽 네 장을 후보에서 뺀다. 남은 `10, 12, 14`의 가운데 `12`를 찾아 두 장 만에 끝낸다.
그림에서는 확인한 카드와 제외한 카드를 다르게 표시한다. 다음에는 카드 순서를 섞어 왜 같은 방법을 보장할 수 없는지 보여 준다.
이 예의 확인 횟수를 모든 입력의 성능으로 일반화하지 않는다.

### 원고와 지면 검토

- 본문은 12살의 지적 수준을 가진 독자가 이해할 수 있는 관점에서 쓴다. 쉬운 낱말만 고르는 것이 목표가 아니라, 배경 지식 없이도 왜 필요하고 어떻게 동작하는지 이해하게 하는 것이 목표다. 장황한 설명은 빼고, 이해에 필요한 설명은 간결하게 더한다.
- 첫 문장에 정의와 용도를 담는다. 이어서 일상의 비유, 단계별 변화, 대안과 장단점, 적용 한계를 설명한다. 비유가 실제 동작과 달라지는 지점도 짚는다.
- 알고리즘은 입력·출력, 전제, 종료 이유, 답이 맞는 이유와 비용을 확인한다. 빈 입력, 중복값, 답이 없는 경우 중 해당하는 예를 점검한다. 일반 용어에 복잡도나 의사 코드를 억지로 붙이지 않는다.
- 의사 코드는 짧은 Python 스타일의 ` ```python ` 블록으로 쓴다. PDF에서 색이 들어간 고정폭 코드로 인쇄한다. 그림은 직접 그리며 [조판 기준](layout.md)을 따른다.
- 알고리즘의 단계별 예시는 표로 쓰지 않고 SVG 그림으로 그린다. 표는 단계 사이의 변화를 알아채기 어렵다. 단계마다 한 줄씩 같은 위치에 상태를 그리고 바뀐 칸을 색으로 구분한다. 결과만 나열하지 말고 값의 이동·비교·교환·방문을 화살표로 이어 단계 사이의 관계를 보여 준다. 한 그림이 복잡해지면 한 항목에 그림을 여러 개 쓴다. 예: [퀵 정렬 그림](../figures/quicksort-steps.svg). [hello-algo](https://www.hello-algo.com/en/chapter_sorting/bubble_sort/)의 단계 그림처럼 표현 방식만 참고하고 그림은 새로 만든다.
- [데이터 형식](data-format.md)에 따라 실제 항목만 `data\entries.jsonl`에 넣는다. `related_ids`는 정본에 존재하는 ID만 가리키며 자동 인쇄되지 않는다. 독자에게 필요한 연결은 본문에도 쓴다.
- `validate`와 `render`로 실제 초안을 확인한다. [출판 절차](publishing.md)에 따라 항목 승인, 권리 확인, 출판 검토를 구분한다. 시범 원고나 검토 양식 생성만으로 승인하지 않는다.


