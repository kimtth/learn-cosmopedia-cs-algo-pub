# 소프트웨어 아키텍처 용어집: 이미지·다이어그램 감사

확인일: 2026-12-16. [원문 Glossary.md](https://raw.githubusercontent.com/kimtth/software-architect-mindmap/refs/heads/main/Glossary.md)와 [추적 목록](software-architect-glossary-inventory.jsonl)을 대조했다. 이미지 12개는 모두 사용자 지정 저장소에서 다운로드해 실제 내용을 읽었고, 다이어그램/코드 5개 추적 행(실제 코드 펜스 6개)은 원문을 읽었다. 미확인 자산은 없다. 아래 줄 번호는 캐시한 `Glossary.md` 기준이며, 이미지의 용어는 해당 `<img>` 줄에 연결된다. 본문을 복사하거나 원본 그림을 백과사전에 넣지 않았다. 그림의 이용 권리는 확인하지 않았으며, 수식·정의·관계는 독립 출처로 검증해야 한다.

- **중복**: 기존 정본·후보·다른 용어집 절에 같은 대상이 있다. 추적은 연결하고 새 독립 항목은 만들지 않는다. **신규 추적**: 이 용어집의 기존 행에서 해당 대상을 찾지 못한 항목이다. 중항목 본문에 넣을 수 있으며, 개별 표제어 수를 뜻하지 않는다. **후보**는 정본이 아니라 기존 후보 목록을 뜻한다.
- 이미지 원본 URL은 `https://raw.githubusercontent.com/kimtth/software-architect-mindmap/refs/heads/main/` 뒤에 아래 `files/images/...`를 붙인 주소다. 원문 외부 링크나 제3자 사이트의 원본은 추가로 내려받지 않았다. 다운로드는 세션 폴더 `files/glossary-assets-audit`에만 했다.
- 용어집, 함께 전달한 주제, 24개 카드 이미지, [How Top AI Labs Are Building RL Agents in 2026](https://blog.dailydoseofds.com/p/how-top-ai-labs-are-building-rl-agents)은 같은 범위에서 대조한다. 카드 목록은 [후보 보고서](software-architect-glossary-candidates.md)의 24개 카드 대조와 연결한다. 이 감사에서 24개 카드 원본 자체는 새로 열지 않았다.

## 이미지 12개

| 원문 줄·절 | 저장소 경로 | 확인한 내용과 중복·신규 추적 |
|---|---|---|
| 217–221 `API Protocols` | `files/images/api_protocols.png` | REST, GraphQL, SOAP, WebSocket, gRPC, MQTT, AMQP, SSE, Webhooks, EDA(Event-Driven Architecture), EDI(Electronic Data Interchange). REST는 `CS-N0063`(1845), WebSocket은 `CS-H01322`(1216), EDA는 `CS-H01058`(1605)과 중복. GraphQL `H01092`(1629·1846), gRPC `H01335`(1847), SSE `H01252`(1620), Webhooks `H01319/H01321`(1621)은 기존 후보. SOAP(1844), MQTT(1214), AMQP(1215)은 원문에 같은 용어가 있다. **EDI만 신규 추적**. EDA는 탐색적 자료 분석의 EDA(568)와 합치지 않는다. 그림의 HTTP/JSON/XML, producer/consumer, queue, exchange, RPC, 클라이언트·서버 등은 설명 또는 예시 요소다. |
| 554–562 `Data Engineering & Data Scientists Vocab 101` | `files/images/data-engineering-101.jpg` | Star Schema, DAG, ETL/ELT, Data Connectors, Data Lake, Data Warehouse, MPP(Massively Parallel Processing). Star Schema `CS-N0112`(1412), Data Lake `CS-H01004`, Data Warehouse `CS-H01015`, DAG `CS-H01485`, ETL `CS-N0110`(1776)은 중복. **신규 추적**: `ELT`는 ETL과 구분(원문 1776은 ETL만), `Data Connectors`, `MPP`/`Massively Parallel Processing`. `DAG`는 유향 비순환 그래프와 같으므로 별도 생성하지 않는다. 그림의 Airflow는 예시 도구이며 용어집의 도구 비교와 연결할 수 있다. |
| 564–568 `Data Engineering & Data Scientists Vocab 101` | `files/images/dailydoseofds01.png` | 제목은 75개이고 실제 용어도 75개다. 아래 A–Z 목록으로 전수 대조했다. |
| 570–574 `Data Engineering & Data Scientists Vocab 101` | `files/images/dailydoseofds02.png` | NumPy 배열 생성·조작·검색·정렬·수학·행렬/벡터 연산. 제목은 40개이고 아래 목록에서도 40개 메서드·속성·연산을 구분한다. NumPy는 기존 후보 `H01181`(정본에 없음), Pandas는 `H01194`. 방법별 독립 항목을 만들지 않고 `NumPy` 중항목 본문에 묶되, 원문에 없는 **NumPy와 개별 메서드 추적**을 만든다. |
| 576–580 `Data Engineering & Data Scientists Vocab 101` | `files/images/dailydoseofds03.png` | Pandas, Polars, SQL, PySpark 비교: Import, Read CSV, Print first 10 rows, Dimensions, Data type, Select column(s), Filter Data, Sort, Fill NaN, Join, Concatenate, Group, Unique values, Rename column, Delete column. Pandas `H01194`, Apache Spark `CS-H01424`는 중복 후보/정본이지만 PySpark는 별도 이름·인터페이스다. SQL은 원문 1658에 SQL vs NoSQL, 1190에 SQL Database가 있으나 도구 비교는 새로 추적한다. **신규 추적**: `Polars`, `PySpark`와 Pandas↔Polars↔SQL↔PySpark 비교(실제 15개 작업). 원문에는 비교 자체가 없는 15개 작업은 중항목 본문에 넣고, 각 라이브러리별 메서드는 같은 작업의 예시로 묶는다. |
| 582–586 `Data Engineering & Data Scientists Vocab 101` | `files/images/dailydoseofds04.png` | Normal, Bernoulli, Binomial, Poisson, Exponential, Gamma, Beta, Uniform, Student t-distribution, Log Normal, Weibull. Normal distribution `H04908`(정본 없음), Bernoulli `H04634`, Exponential `H04749`, Uniform `H05033`은 후보. Binomial `CS-N0336`, Poisson `CS-N0337`은 정본. Gaussian distribution(568)과 Normal distribution은 같은 대상이다. **신규 추적**: Gamma, Beta, Student t-distribution, Log Normal, Weibull. `Student's t-test` `CS-N0339`는 분포와 다른 개념이다. |
| 588–592 `Data Engineering & Data Scientists Vocab 101` | `files/images/dailydoseofds05.png` | Centroid-based: KMeans, KMeans++, KMedoids. Connectivity-based: Hierarchical Clustering(Agglomerative/Divisive). Density-based: DBSCAN, OPTICS, HDBSCAN. Graph-based: Affinity Propagation, Spectral Clustering. Distribution-based: Gaussian Mixture Models(GMMs). Compression-based: BIRCH. KMeans `ALGO-H00478`, KMeans++ `H00479`, KMedoids `CS-N0391`, Hierarchical `ALGO-N0282`, DBSCAN `ALGO-H00473`, OPTICS `H00484`, Spectral `CS-N0354`, Gaussian Mixture `H04775`는 기존 항목·후보. **신규 추적**: HDBSCAN, Affinity Propagation, BIRCH와 6개 분류·알고리즘 비교, Agglomerative/Divisive 구분. `e-means`(사용자 카드 11)는 KMeans로 합치지 않는다. |
| 594–598 `Data Engineering & Data Scientists Vocab 101` | `files/images/dailydoseofds06.png` | 25개 칸 중 24개에 수학 개념이 있고 마지막 `What will you add?`는 빈칸이다. Gradient Descent, Normal distribution, Z-score, Sigmoid, Correlation, Cosine similarity, Naive Bayes, MLE, OLS, F1 Score, ReLU, Softmax, R2 score, MSE, MSE + L2 Reg, Eigen vectors, Entropy, KMeans, KL Divergence, Log-loss, SVM, Linear regression, SVD, Lagrange multiplier. 중복: Gradient Descent `ALGO-H00399`, Normal `H04908`, Sigmoid `H04841`(Logistic sigmoid 후보), Correlation `CS-N0316`, Cosine similarity `CS-N0300`, Naive Bayes `CS-H00628`, MLE `H04860`, OLS `CS-N0402`와 연결, F1 `H04750`(F-score), Softmax `CS-N0189`, MSE `H04863`, Eigenvectors `CS-N0038`, Entropy `CS-N0012`, KMeans `ALGO-H00478`, KL `CS-N0351`, SVM `CS-H00643`, Linear regression `CS-H04834`, SVD `ALGO-H04987`, Lagrange `H04822`. **신규 추적**: Z-score, ReLU, R2 score, MSE+L2(기존 정칙화 `CS-H01229`와 연결), Log-loss(교차 엔트로피와 연결하되 회귀 손실이 아님). `MLE`는 사용자 카드 10(최대우도법), Lagrange는 카드 17과 같은 대상이다. |
| 600–604 `Data Engineering & Data Scientists Vocab 101` | `files/images/dailydoseofds07.png` | 회귀: Mean Bias Error, Mean Absolute Error(MAE/L1), Mean Squared Error(MSE/L2), Root Mean Squared Error(RMSE), Huber Loss, Log Cosh Loss. 분류: Binary Cross Entropy(BCE), Hinge Loss, Cross Entropy Loss, KL Divergence. MSE `H04863`, 교차 엔트로피 `CS-H00989`, KL `CS-N0351`는 중복. **신규 추적**: Mean Bias Error, MAE/L1, RMSE, Huber, Log Cosh, Hinge, BCE의 이진 구분. `L1/L2`는 손실 이름뿐 아니라 정칙화에도 쓰이므로 598·604의 맥락을 구분한다. |
| 957–961 `Message Broker Pattern` | `files/images/message-broker-patterns.png` | 패널 5개: Transactional Outbox Pattern, CQRS, CQRS with Event Sourcing, Saga Pattern, Competing Consumers Pattern. 모두 원문 963–967과 중복. CQRS는 기존 후보 `H00955`, Event Sourcing은 `CS-N0117`. 추가로 이미지의 `Event Store`, `Eventual Consistency`, `Message Queue`와 `Write/Read Database`를 확인했다. Eventual Consistency는 `CS-H05579`, Message Queue는 `CS-N0118`과 중복. **신규 추적**: `Event Store`는 Event Sourcing과 연결하되 별도 저장소 개념이다. `Read Outbox Table`, `Order/Payment/Shipping Event`, `Consumer A/B/C`는 예시 요소로 상위 패턴 본문에만 둔다. |
| 1807–1811 `Top 20 System Design Concepts` | `files/images/top20-system-design-concepts.png` | 20개: Load Balancing, Caching, Database Sharding, Replication, CAP Theorem, Consistent Hashing, Message Queues, Rate Limiting, API Gateway, Microservices, Service Discovery, CDNs, DB Indexing, Partitioning, Eventual Consistency, WebSockets, Scalability, Fault Tolerance, Monitoring, AuthN & AuthZ. 기존 정본: Load Balancing `CS-H05369`, Replication `CS-N0107`, CAP `CS-H00964`, Consistent Hashing `ALGO-H00980`, Rate Limiting `CS-H01220`, Microservices `CS-H01155`, CDN `CS-N0057`, WebSocket `CS-H01322`, Scalability `CS-H01246`, Fault Tolerance `CS-N0134`, Eventual Consistency `CS-H05579`, Authentication `CS-H00928`, Authorization `CS-H00929`, Message Queue `CS-N0118`. 기존 후보: Caching `H00962`, API Gateway `H00912`(원문 212·1550·1630), Service Discovery `H01257`, DB Indexing `H01017`; Sharding은 `H01260`(원문 383·1474·1663), Partitioning은 612·1474·1663–1664. **신규 추적**: `Monitoring`의 일반 개념(원문 406·1586은 Health Endpoint Monitoring이며 같은 대상이 아님). 나머지는 중복이며 20개 제목 자체는 상위 절에 연결한다. |
| 1833–1837 `Transfer Learning, Fine-tuning, Multitask Learning and Federated Learning` | `files/images/ml-learning-types.png` | Transfer Learning `CS-H01294`, Fine-tuning `CS-EN-H04758`(한국어 정본 미확인, 197), Federated Learning `H01071`은 기존 항목·후보. Multitask Learning은 원문 제목 1833에 있고 기존 후보 `H04884`(Multi-task learning)도 있으나 용어집에서는 별도 행이 없다. **신규 추적**: `Multitask Learning`의 용어집 별도 행(후보와 연결)과 그림의 `Shared network`, `Task-specific branches`, `Gradient flow / No gradient flow`, `Edge device / Cloud / Personalization` 비교. `Shared network`는 공통 모델 구조, `Task 1/2`는 예시다. 원문 제목의 네 방법은 서로 합치지 않는다. |

### 75개 용어 이미지: A–Z 전수 대조 (568행)

각 줄의 용어는 같은 그림 안의 그룹이다. `중복`은 정본·기존 후보·용어집의 다른 절에 같은 대상이 있음을 뜻한다. `신규`는 이 용어집의 기존 행에서 같은 대상을 찾지 못한 것으로, 아래에서 별도로 표시했다.

| 그룹 | 그림의 용어 및 판정 |
|---|---|
| A | Accuracy(후보 `H04605`), Area Under Curve(AUC; 후보 `H00916`), ARIMA(**신규**) |
| B | Bias(후보 `H04636`; 일반 Bias와 알고리즘 편향 `CS-N0196`은 구분), Bayes Theorem(`CS-H00936`), Binomial Distribution(`CS-N0336`) |
| C | Clustering(후보 `H00619`), Confusion Matrix(`CS-H00979`), Cross-validation(`CS-H00990`) |
| D | Decision Trees(`ALGO-H03209`), Dimensionality Reduction(`CS-H03223`), Discriminative Model(**신규**) |
| E | Ensemble(`CS-N0298`), EDA(`CS-N0346`, Exploratory Data Analysis), Entropy(`CS-N0012`) |
| F | Feature Engineering(`CS-H01068`), F-score(후보 `H04750`), Feature Extraction(후보 `H03246`) |
| G | Gradient Descent(`ALGO-H00399`, 원문 189), Gaussian Distribution(Normal distribution `H04908`와 중복), Gradient Boosting(`ALGO-H03273`) |
| H | Hypothesis(`CS-N0041`의 통계적 가설 검정과 연결; 독립 가설 개념은 **신규**), Hierarchical Clustering(`ALGO-N0282`), Heteroscedasticity(**신규**) |
| I | Information Gain(**신규**), Independent Variable(**신규**), Imbalance(**신규**; 데이터/클래스 불균형인지 그림만으로 범위 불명) |
| J | Jupyter(후보 `H01121`, Jupyter Notebook), Joint Probability(후보 `H04813`), Jaccard Index(`CS-N0388`) |
| K | Kernel Density Estimation(**신규**; 사용자 카드 16과 같은 대상), KS Test(`CS-N0340`), KMeans Clustering(`ALGO-H00478`; 카드 12) |
| L | Likelihood(**신규**; 최대우도 `H04860`과 구분), Linear Regression(`CS-H04834`), L1/L2 Regularization(`CS-H01229`와 연결; L1/L2의 개별 구분은 **신규**) |
| M | Max Likelihood Estimation(후보 `H04860`; 사용자 카드 10과 같은 대상), Multicollinearity(**신규**), Mutual Information(**신규**) |
| N | Naive Bayes(`CS-H00628`), Normalisation(후보 `H01180`은 데이터베이스 정규화, `CS-H03138`은 배치 정규화; 일반 데이터 정규화는 **신규**, 통계의 표준화와도 구분), Null Hypothesis(**신규**) |
| O | Overfitting(`CS-H01192`, 원문 191), Outliers(**신규**), One-hot encoding(**신규**) |
| P | PCA(`ALGO-H03378`), Precision(`CS-H01205`), P-value(`CS-N0343`) |
| Q | QQ-Plot(**신규**), QR decomposition(**신규**; `H00325` QR algorithm과 같은 대상으로 단정하지 않음) |
| R | Random Forest(`CS-H00636`), Recall(`CS-H01205`), ROC Curve(`CS-N0191`) |
| S | SVM(`CS-H00643`), Standardisation(**신규**; 일반 데이터 정규화와 구분), Sampling(후보 `H02414` 등은 특정 기법; 일반 통계적 샘플링은 **신규**) |
| T | t-SNE(`ALGO-N0281`), T-distribution(**신규**; Student t-distribution 586과 합침), Type I/II Error(**신규**) |
| U | Underfitting(후보 `H01301`), UMAP(**신규**), Uniform Distribution(후보 `H05033`) |
| V | Variance(**신규**; 편향-분산 트레이드오프 `CS-H03144`와 구분), Validation Curve(**신규**), Vanishing gradient(`CS-N0190`) |
| W | Word Embedding(`CS-H03476`), Word Cloud(**신규**), Weights(후보 `H05050`, 원문 172; 문맥은 모형 가중치) |
| X | XGBoost(후보 `H03478`), XLNet(**신규**) |
| Y | YOLO(**신규**), Yellowbrick(**신규**; 시각화 도구명) |
| Z | Z-score(**신규**; 598과 합침), Z-test(**신규**; `H03745` Z test culling은 다른 대상), Zero-shot learning(후보 `H05056`) |

### NumPy 40개(574행)

- 생성 11: `np.array(<list>)`, `np.array(<list-of-lists>)`, `np.array(<pandas-series>)`, `df.values`, `np.zeros`, `np.ones`, `np.eye`, `np.arange`, `np.linspace`, `np.random.randint`, `np.random.rand`.
- 조작 6: `array.reshape`, `array.transpose`/`array.T`(한 개), `np.concatenate`, `np.flatten`, `np.unique`, `array.tolist`.
- 검색 4: `np.argmax`, `np.argmin`, `np.where`, `np.nonzero`. 정렬 2: `np.sort`, `np.argsort`.
- 수학 13: `np.sin`, `np.cos`, `np.tan`, `np.floor`, `np.ceil`, `np.rint`, `np.round`, `np.exp`, `np.log`, `np.sqrt`, `np.sum`, `np.mean`, `np.std`.
- 행렬·벡터 4: `np.dot`, `np.matmul`, `@`, `np.linalg.norm`. `np.flatten`은 그림의 실제 표기이며 일반적인 NumPy API의 `ndarray.flatten()`과 다르다. 예제 구문은 출판 전에 공식 문서와 대조한다.

## 다이어그램·코드 5개 추적 행(펜스 6개)

| 원문 줄·절 | 확인한 내용과 중복·신규 추적 |
|---|---|
| 437–492 `CPU 101` (433) | `mermaid` 펜스 한 개. 부트/프로세스/메모리: UEFI/BIOS, GRUB, Kernel Init, PID 1, fork(), exec(), IDT, User/Kernel Pages, IP, Registers, MMU, Page Table, PIT, Scheduler, Ring 0/3. 화살표에는 `rax/rdi/rsi`, `clone`, COW, `execve`, ELF, SYSRET, `CR3`, 가상 주소·페이지 테이블 탐색·타이머 IRQ가 있다. Inventory에는 노드 라벨만 `diagram-term` 17개(440–472), 화살표의 **`rax/rdi/rsi`(446·451), `clone`/COW(446), `execve`/ELF(448–449), SYSRET(451), `CR3`/타이머 IRQ(471·474)**는 별도 행이 없으므로 신규 추적한다. CPU 텍스트 494–522가 fork/exec, IDT, MMU, Ring 0/3, COW, ELF 등을 다시 설명하므로 별도 표제어를 중복 생성하지 않는다. Registers는 원문 후보 `H04385`와 실제 정본 `CS-N0026`(프로세서 레지스터) 모두 연결한다. `syscall`/`execve`는 같은 호출이 아니며, CPU·운영체제 구현 예시로 구분한다. |
| 774–787 `Generic: PECS (Producer Extends, Consumer Super)` (764) | `java` 펜스 한 개. `List<? extends Shape>`, `for (Shape shape : shapes)`, `shape.draw()`, `List<? super Shape>`, `shapes.add(new Circle())`, `shapes.add(new Rectangle())`. `java`라는 추적 행은 언어 Java `CS-H01119`와 중복이다. `produce`/`consume`, `Shape`/`Circle`/`Rectangle`은 예시이며 새 항목이 아니다. **신규 추적**: `? extends T`/`? super T`의 bounded wildcard, `Covariance`/`Contravariance`의 타입 분산 의미. `Covariance`라는 통계 개념 `CS-N0398`과 합치지 않는다. `Pepper Cola`/`Corn Salsa`(770·772)는 암기 도구로 상위 PECS 본문에만 둔다. |
| 1009–1079 `Network Design 101` (979) | `mermaid` sequenceDiagram 한 개. Inventory에는 `mermaid` 행만 있고 노드·화살표 행은 없다. Host(PC/Laptop), Access Switch(L2), Distribution Switch(L3/Router), Core Router, Edge Firewall/Router, ISP Router(Internet Gateway), External Server, VLAN 10, Ethernet Frame, 802.1Q VLAN tagging, ARP Request/Reply, SVI(Vlan10)/default gateway, Inter-VLAN routing, IGP(OSPF/EIGRP/RIP), BGP, NAT/PAT, Reverse NAT, SNMP가 나온다. Ethernet `CS-N0049`, BGP `CS-N0069`, NAT `CS-N0052`와 중복. **신규 추적**: `802.1Q VLAN tagging`, `SVI`, `Inter-VLAN routing`, `IGP`, `RIP`/`RIPv2`, `OSPF`, `EIGRP`, `SNMP`, `ARP`, `L2/L3 Switch`, `VLAN`, `PAT`/`NATP`, `Reverse NAT`와 `E2E Network flow`. `PAT`는 원문 995, Reverse NAT는 1071에 나타난다. `RIP`은 Routing Information Protocol로, round trip(1449–1450)과 다른 대상이다. 줄 1013–1019는 장치 역할 예시이며 별도 항목을 만들지 않는다. |
| 1322–1326, 1335–1342 `Software Defined Networking (SDN)` (1316) | `mermaid` 펜스 두 개, Inventory는 1322·1335를 한 행에 묶었다. Application layer, SDN controller/control layer, Infrastructure layer/physical switches/data plane, Northbound/Southbound APIs, Controller, Southbound/Northbound Interface, OpenFlow, SDN Switches, Network Devices, SDN Applications. Inventory의 `diagram-term`은 1324·1325·1337–1341에 있다. **신규 추적**: `OpenFlow`(1329·1338), `Data Plane`(1325), `Control Plane/Control layer`(1324), `Northbound API`와 `Southbound API`(1324–1325·1329·1332), `SDN Controller`/`SDN Switches`/`SDN Applications`는 개별 용어를 중항목에 연결. `Network Devices`는 1331과 1339에 중복된다. `API` 자체는 `CS-H02790`과 중복이며, OpenFlow와 일반 API를 합치지 않는다. |
| 1860–1906 `Windows UI Development Frameworks` (1852) | `mermaid` 펜스 한 개. WinUI 3, UWP, .NET MAUI, WPF, Windows Forms, Uno Platform, Win32 MFC, PWA, React Native for Windows, Blazor Hybrid, WebAssembly가 나온다. Inventory의 노드 라벨은 1862–1872에 있다. **신규 추적**: `WinUI 3`/`Windows App SDK`(1854·1856), `UWP`, `.NET MAUI`, `WPF`, `Windows Forms`(1856은 Windows Form), `Uno Platform`(1856은 Uno), `Win32 MFC`(1856은 Win32; MFC는 별도 확장), `React Native for Windows`, `Blazor Hybrid`(후보 `H00941`의 `Blazor`와 연결하되 같은 대상인지 별도 확인), `WebAssembly`는 기존 후보 `H01316`(1867)과 중복. PWA는 후보 `H01193`과 중복. 그림이 표현한 플랫폼·의존 관계는 사실이 아니라 원문 주장으로 취급하고 공식 문서로 검증한다. 범례(1890)는 용어가 아니다. |

## 함께 대조한 자료: RL 에이전트 보상 설계

- [How Top AI Labs Are Building RL Agents in 2026](https://blog.dailydoseofds.com/p/how-top-ai-labs-are-building-rl-agents), Avi Chawla, 2026-04-27. 글의 그림은 RL 상태·행동·보상·다음 상태, RLHF/PPO의 네 모형, RLVR/GRPO의 검증과 그룹 비교, RULER의 상대 평가 흐름을 설명한다. 원문 그림은 복사하지 않고 관계만 추적한다.
- 기존 항목과 연결: 강화 학습 `CS-H00637`, RLHF `CS-H03404`. PPO는 기존 후보 `H03385`이며 정본에는 없다. 신규 추적: GRPO, RLVR, RULER, Constitutional AI, Universal Verifiers, 보상 모형, 가치 모형·비평가, 참조 정책, KL 패널티, 궤적·그룹, 평가 루브릭, LLM-as-judge, OpenPipe ART. `Universal Verifiers`는 글에서 세부 내용이 공개되지 않았다고 하므로 공식 자료 확인 전에는 제품·방법의 세부 성질을 확정하지 않는다.
- 같은 주제의 그림과 용어는 `RL 에이전트 보상 설계` 중항목에 연결한다. PPO·GRPO·RLVR·RULER처럼 독립적으로 설명할 대상은 개별 항목으로 검토한다. `ART`는 구현 프레임워크로 구분하고 알고리즘과 합치지 않는다.

## 처리 제안

- 이미지 자체의 경로 행은 12개 모두 남기되, 이미지 안의 용어는 각각 소속 절과 원문 `<img>` 줄을 연결한다. 다이어그램/코드의 추적 행은 현재처럼 5개를 유지하고, 실제 펜스 수와 누락된 라벨·화살표를 구분한다.
- **이미지에서만 보이는 개념**은 중항목 본문으로 반영하되 `신규`로 표시한 용어는 추적에서 빠뜨리지 않는다. 중복은 다른 절·후보·정본에 연결하고 다시 개별 항목으로 만들지 않는다. 24개 카드의 `K-means`, `Kernel Density Estimation`, `Maximum Likelihood Estimation`, `Lagrange Multipliers`도 같은 개념이므로 이 이미지들의 행과 연결한다. `e-means`는 별개다.
- 수식·도구 설명·플랫폼 관계는 실제 출처를 확인해 새 문장으로 작성한다. 원문 이미지, 코드 예시, 보호 원문은 복사하지 않는다. 미확인 자산은 없지만 **원본 그림의 이용 권리와 수식의 정확성은 이 감사에서 승인하지 않았다.**
