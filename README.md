# AI Video Platform

AI 기반 영상 분석 및 편집 플랫폼입니다. 원본 영상을 분석하고, 추출된 데이터를 바탕으로 편집 구성을 생성한 뒤, 사용자가 원하는 형태의 영상 콘텐츠를 제작하고 내보내는 것을 목표로 합니다.

단순한 영상 콘텐츠 추천 도구가 아니라 **영상의 분석부터 재구성, 편집, 렌더링, 게시까지 연결하는 AI-powered Video Production Platform**을 지향합니다.

---

## 1. Project Overview

### Goals

- 원본 영상 업로드 및 미디어 데이터 추출
- 영상의 장면(Scene), 오디오(Audio), 시각 정보(Visual) 분석
- 분석 결과를 기반으로 AI 편집 계획 생성
- Timeline 기반 비파괴 편집
- FFmpeg 기반 영상 렌더링 및 내보내기
- YouTube Shorts, Instagram Reels, TikTok 등 플랫폼별 콘텐츠 제작 및 게시

### Core Workflow

```mermaid
flowchart TD
    A[Upload Source Video] --> B[Media Processing]
    B --> C[Video Analysis]
    C --> D[Context Building]
    D --> E[AI Intelligence Analysis]
    E --> F[Supervisor]
    F --> G[Agent Execution]
    G --> H[Editing Plan]
    H --> I[Timeline Generation]
    I --> J[User Review]
    J --> K[Rendering]
    K --> L[Export]
    L --> M[Publishing]
```

---

## 2. Tech Stack

| Category           | Technology                  |
| ------------------ | --------------------------- |
| Backend            | Python, FastAPI             |
| AI Orchestration   | LangGraph                   |
| LLM Integration    | LangChain, LangChain Ollama |
| Local LLM          | Ollama                      |
| Data Validation    | Pydantic                    |
| Video Processing   | FFmpeg                      |
| Frontend           | React, Vite                 |
| Styling            | Tailwind CSS                |
| Server State       | TanStack Query              |
| Client State       | Zustand                     |
| Package Management | uv                          |
| Containerization   | Docker                      |

### Local LLM

현재 외부 유료 API에 의존하지 않고 로컬 LLM을 사용하는 방향으로 개발합니다.

기본 Provider 설정:

```python
ChatOllama(
    model="qwen2.5:7b",
    temperature=0,
)
```

실제 실행 환경에 설치된 모델명과 설정은 별도로 확인해야 합니다.

---

## 3. System Architecture

전체 시스템은 책임에 따라 다음 계층으로 분리합니다.

```mermaid
flowchart TB
    API[Application / API Layer]
    ORCH[Orchestration Layer]
    AGENT[Agent Layer]
    DOMAIN[Domain Layer]
    INFRA[Infrastructure Layer]

    API --> ORCH
    ORCH --> AGENT
    AGENT --> DOMAIN
    DOMAIN --> INFRA
```

### Application / API Layer

FastAPI 기반으로 외부 요청을 처리합니다.

주요 책임:

- 영상 업로드
- 프로젝트 및 작업 관리
- AI 작업 실행 요청
- 실행 상태 조회
- 편집 결과 및 렌더링 요청

### Orchestration Layer

LangGraph 기반 Supervisor가 전체 작업을 조율합니다.

주요 책임:

- 사용자 요청 분석
- 작업 의도(Intent) 분류
- 실행 계획(Execution Plan) 생성
- Agent 실행 순서 결정
- 실행 결과 추적
- 사용자 확인 및 승인 처리

### Agent Layer

각 Agent는 독립적인 역할을 담당합니다.

| Agent                | Responsibility                  |
| -------------------- | ------------------------------- |
| Video Analysis Agent | 영상 분석 및 분석 결과 활용     |
| Video Editing Agent  | 편집 계획 및 Timeline 구성      |
| Content Agent        | 제목, 설명, 자막 등 콘텐츠 생성 |
| Publishing Agent     | 플랫폼별 게시 준비 및 게시      |

Agent는 LLM을 활용한 판단과 작업 조율을 담당합니다. 실제 영상 처리나 렌더링처럼 결정적인 실행이 필요한 작업은 Python Service 및 FFmpeg에 위임합니다.

### Domain Layer

영상 편집에 필요한 핵심 비즈니스 모델을 관리합니다.

주요 도메인:

- Video
- Media
- Project
- Timeline
- Rendering

### Infrastructure Layer

외부 기술 및 실행 환경과의 연결을 담당합니다.

- Ollama / LLM Provider
- File Storage
- Database
- FFmpeg
- Background Processing
- LangGraph Checkpointer

---

## 4. Video Processing Pipeline

기존에 구현한 영상 분석 기능을 재사용합니다.

분석 기능은 콘텐츠 추천을 위한 별도 기능이 아니라, 원본 영상을 재구성하고 편집하기 위한 기반 데이터를 확보하는 과정입니다.

| Component             | Responsibility                                        |
| --------------------- | ----------------------------------------------------- |
| Scene Detection       | 영상의 장면 구간 추출                                 |
| Audio Extraction      | 원본 영상에서 오디오 추출                             |
| Audio Transcription   | 오디오를 텍스트로 변환                                |
| Visual Analysis       | 장면의 시각적 요소 분석                               |
| Context Building      | 추출된 분석 데이터를 통합                             |
| Intelligence Analysis | 통합 데이터를 바탕으로 영상의 의미와 활용 가능성 분석 |

### Processing Strategy

```mermaid
flowchart TD
    A[Source Video] --> B[Scene Detection]
    A --> C[Audio Extraction]
    B --> D[Visual Analysis]
    C --> E[Audio Transcription]
    D --> F[Context Building]
    E --> F
    F --> G[Intelligence Analysis]
    G --> H[Analysis Results]
```

각 처리 결과는 DB 또는 Storage에 저장하고, 이후 Agent가 결과를 참조할 수 있도록 ID 기반으로 관리합니다.

기존 분석 기능을 중복 구현하지 않고 Agent와 연결하는 것이 기본 원칙입니다.

---

## 5. Supervisor & LangGraph

현재 개발의 핵심 영역입니다.

Supervisor는 사용자의 자연어 요청을 분석하고, 요청을 수행하기 위해 어떤 Agent를 어떤 순서로 실행할지 결정합니다.

### Execution Flow

```mermaid
flowchart TD
    A[START] --> B[Supervisor]
    B --> C{Clarification / Approval Required?}
    C -->|Yes| D[END - Wait for User]
    C -->|No| E[Agent Router]
    E --> F[Execute Agent]
    F --> G[Update Execution Result]
    G --> H{Pending Agent Exists?}
    H -->|Yes| E
    H -->|No| I[Finalize]
    I --> J[END]
```

### 5.1 GraphState

파일:

`backend/app/core/state.py`

LangGraph 내부에서 실행 상태를 전달하기 위한 TypedDict입니다.

주요 데이터:

| Field                  | Description              |
| ---------------------- | ------------------------ |
| `thread_id`            | Graph 실행 스레드 ID     |
| `task_id`              | 작업 ID                  |
| `user_id`              | 사용자 ID                |
| `project_id`           | 프로젝트 ID              |
| `user_request`         | 사용자 요청              |
| `intent`               | 요청 의도                |
| `requirements`         | 요청에서 추출한 요구사항 |
| `source_video_ids`     | 원본 영상 ID 목록        |
| `execution_plan`       | Agent 실행 계획          |
| `current_agent`        | 현재 실행 중인 Agent     |
| `next_agent`           | 다음 실행 대상 Agent     |
| `analysis_results`     | 분석 결과 참조           |
| `editing_plan`         | 편집 계획                |
| `timeline_id`          | Timeline 참조 ID         |
| `generated_content`    | 생성된 콘텐츠            |
| `agent_results`        | Agent 실행 결과 목록     |
| `task_status`          | 전체 작업 상태           |
| `requires_approval`    | 사용자 승인 필요 여부    |
| `clarification_needed` | 추가 정보 필요 여부      |
| `errors`               | 실행 중 발생한 오류      |

**설계 원칙:** GraphState에 대용량 영상 데이터나 분석 payload를 직접 저장하지 않습니다. 실제 데이터는 DB 또는 Storage에 보관하고 GraphState에는 참조 ID만 전달합니다.

### 5.2 Task Status

작업의 전체 진행 상태를 표현합니다.

```python
TaskStatus = Literal[
    "pending",
    "planning",
    "running",
    "waiting_for_input",
    "waiting_for_approval",
    "completed",
    "failed",
]
```

### 5.3 Agent Status

개별 Agent의 실행 상태를 표현합니다.

```python
AgentStatus = Literal[
    "pending",
    "running",
    "completed",
    "failed",
]
```

### 5.4 Execution Plan

Supervisor가 생성하는 실행 계획입니다.

```python
class ExecutionStep(TypedDict):
    agent: AgentName
    action: str
    status: AgentStatus
    input_refs: list[str]
    output_refs: list[str]
```

예시:

```json
[
  {
    "agent": "video_analysis",
    "action": "Analyze source video",
    "status": "pending",
    "input_refs": [],
    "output_refs": []
  },
  {
    "agent": "video_editing",
    "action": "Create editing plan",
    "status": "pending",
    "input_refs": [],
    "output_refs": []
  }
]
```

---

## 6. Decision Provider

파일:

- `backend/app/core/decision/base.py`
- `backend/app/core/decision/ollama.py`
- `backend/app/core/decision/__init__.py`

LLM 구현체와 Supervisor를 분리하기 위해 Provider 추상화를 사용합니다.

### DecisionProvider

```python
class DecisionProvider(ABC):

    @abstractmethod
    async def analyze(
        self,
        user_request: str,
        source_video_ids: list[str],
        project_id: str | None = None,
        analysis_results: dict | None = None,
    ) -> SupervisorDecision:
        raise NotImplementedError
```

현재 구현체는 `OllamaDecisionProvider`입니다.

### OllamaDecisionProvider

- ChatOllama 사용
- Structured Output을 통한 응답 구조화
- Pydantic Schema 기반 결과 검증
- `temperature=0` 설정

```python
structured_llm = ChatOllama(
    model="qwen2.5:7b",
    temperature=0,
).with_structured_output(SupervisorDecision)
```

향후 다른 LLM Provider를 추가하더라도 Supervisor의 핵심 로직을 변경하지 않도록 설계합니다.

외부 Hosted Model인 Jev 등의 도입은 현재 범위에서 제외하고, 필요할 때 Provider 구현체를 추가할 수 있도록 확장성을 유지합니다.

---

## 7. Supervisor Decision Schema

파일:

`backend/app/core/schemas.py`

LLM이 반환하는 Supervisor의 판단 결과를 Pydantic으로 검증합니다.

### Intent

```python
Intent = Literal[
    "analyze_video",
    "create_edit",
    "generate_content",
    "publish",
    "full_workflow",
    "unknown",
]
```

### AgentName

```python
AgentName = Literal[
    "video_analysis",
    "video_editing",
    "content",
    "publishing",
]
```

### SupervisorDecision

주요 필드:

| Field                    | Description               |
| ------------------------ | ------------------------- |
| `intent`                 | 사용자 요청의 주요 의도   |
| `requirements`           | 구조화된 요구사항         |
| `execution_plan`         | 실행할 Agent 및 작업 목록 |
| `requires_approval`      | 사용자 승인 필요 여부     |
| `clarification_needed`   | 추가 정보 필요 여부       |
| `clarification_question` | 사용자에게 요청할 질문    |

Supervisor는 Provider의 분석 결과를 받아 GraphState에 실행 계획을 반영합니다.

---

## 8. Agent Execution

### Agent Registry

파일:

`backend/app/core/agents/registry.py`

Agent 이름과 실제 LangGraph Node를 연결하는 Registry입니다.

현재 등록 대상:

```python
AGENT_REGISTRY = {
    "video_analysis": create_agent_node("video_analysis"),
    "video_editing": create_agent_node("video_editing"),
    "content": create_agent_node("content"),
    "publishing": create_agent_node("publishing"),
}
```

현재 Agent Node는 실제 영상 분석이나 편집을 수행하는 구현체가 아니라, 실행 계획의 상태를 갱신하는 Placeholder입니다.

실제 작업 기능은 이후 각 Agent의 Service 및 Tool과 연결합니다.

### AgentExecutionResult

각 Agent의 실행 결과를 일관된 형식으로 관리하기 위한 Pydantic Schema입니다.

```python
class AgentExecutionResult(BaseModel):
    agent: AgentName
    status: Literal[
        "completed",
        "failed",
    ]

    output_refs: list[str] = Field(
        default_factory=list,
        description="References to generated outputs",
    )

    error: str | None = Field(
        default=None,
        description="Error message when execution fails",
    )
```

예시:

```json
{
  "agent": "video_analysis",
  "status": "completed",
  "output_refs": [
    "scene-analysis-001",
    "transcription-001",
    "visual-analysis-001"
  ],
  "error": null
}
```

Agent 실행 결과는 `GraphState.agent_results`에 누적합니다.

실제 분석 데이터는 저장소에 보관하고 `output_refs`로 연결합니다.

---

## 9. Graph Builder & Router

파일:

- `backend/app/core/graph/router.py`
- `backend/app/core/graph/builder.py`

### Router

`route_to_next_agent()`는 Execution Plan을 순회하면서 다음 실행 대상 Agent를 결정합니다.

기본 규칙:

1. Execution Plan에서 `pending` 상태인 첫 번째 Agent를 찾습니다.
2. 해당 Agent를 다음 실행 대상으로 반환합니다.
3. 실행할 Agent가 없으면 종료 단계로 이동합니다.

### Graph Builder

`build_graph()`는 LangGraph StateGraph를 구성합니다.

주요 구성:

- `START`
- `supervisor`
- Agent Nodes
- `finalize`
- `END`

Supervisor 실행 후에는 사용자 추가 입력이나 승인이 필요한지 확인합니다.

이후 Router가 실행할 Agent를 결정하고, 각 Agent 실행이 끝나면 다시 Router를 거쳐 다음 Agent로 이동합니다.

모든 작업이 끝나면 Finalize Node에서 최종 작업 상태를 갱신합니다.

---

## 10. Current Project Structure

현재 대화에서 확인된 주요 파일과 구현 대상입니다.

```text
ai-video-platform/
│
├── backend/
│   └── app/
│       ├── core/
│       │   ├── __init__.py
│       │   ├── state.py
│       │   ├── schemas.py
│       │   ├── supervisor.py
│       │   │
│       │   ├── decision/
│       │   │   ├── __init__.py
│       │   │   ├── base.py
│       │   │   └── ollama.py
│       │   │
│       │   ├── agents/
│       │   │   └── registry.py
│       │   │
│       │   └── graph/
│       │       ├── __init__.py
│       │       ├── builder.py
│       │       └── router.py
│       │
│       ├── domains/
│       └── infrastructure/
│
├── tests/
│   └── core/
│       └── test_graph_builder.py
│
├── pyproject.toml
└── README.md
```

위 구조는 현재 확인된 주요 파일 중심이며, 전체 디렉터리 구조를 의미하지는 않습니다.

---

## 11. Testing

테스트는 pytest와 pytest-asyncio 기반으로 작성합니다.

### Test Strategy

실제 LLM을 호출하지 않고 Fake Decision Provider를 주입해 Graph 실행 로직을 검증합니다.

```python
class FakeDecisionProvider:
    async def analyze(self, **kwargs):
        return SupervisorDecision(
            intent="analyze_video",
            requirements={},
            execution_plan=[
                {
                    "agent": "video_analysis",
                    "action": "Analyze source video",
                }
            ],
            requires_approval=False,
            clarification_needed=False,
            clarification_question=None,
        )
```

### Current Test Cases

`tests/core/test_graph_builder.py`

| Test                                  | Purpose                                       |
| ------------------------------------- | --------------------------------------------- |
| `test_graph_executes_supervisor`      | Supervisor의 요청 분석 및 실행 계획 생성 검증 |
| `test_graph_executes_agents_in_order` | Agent 실행 순서, 실행 상태 및 결과 기록 검증  |

### Run Tests

특정 테스트 실행:

```bash
uv run pytest tests/core/test_graph_builder.py::test_graph_executes_agents_in_order -v
```

Core 전체 테스트:

```bash
uv run pytest tests/core/ -v
```

전체 테스트:

```bash
uv run pytest -v
```

---

## 12. Architecture Principles

개발 과정에서 다음 원칙을 유지합니다.

### 1. Separate Decision and Execution

LLM은 판단과 계획 수립을 담당합니다.

실제 영상 처리, 파일 조작, 렌더링은 Python Service와 FFmpeg가 담당합니다.

### 2. Reference-Based State Management

GraphState에는 대용량 데이터를 직접 넣지 않습니다.

DB 및 Storage에 저장한 데이터를 ID로 참조합니다.

### 3. Provider Abstraction

특정 LLM에 종속되지 않도록 DecisionProvider 인터페이스를 유지합니다.

### 4. Reuse Existing Processing Components

이미 구현한 Scene Detection, Audio Extraction, Transcription, Visual Analysis 등의 기능을 재사용합니다.

동일한 기능을 Agent 내부에 중복 구현하지 않습니다.

### 5. Non-destructive Editing

원본 영상은 보존합니다.

편집 결과는 원본 파일 자체를 수정하는 대신 Timeline 명세로 관리합니다.

### 6. Human-in-the-loop

영상의 최종 편집 및 렌더링 과정에서 필요한 경우 사용자 검토와 승인을 거치도록 설계합니다.

---

## 13. Development Roadmap

### Phase 1. Core Architecture & Orchestration

- [x] GraphState 기본 구조 설계
- [x] Supervisor Decision Schema 설계
- [x] DecisionProvider 추상화
- [x] Ollama Decision Provider 구현
- [x] Supervisor Node 구현
- [x] Agent Router 구현
- [x] Agent Registry 기본 구조 구현
- [x] LangGraph Builder 구현
- [x] Agent 실행 상태 갱신
- [x] Supervisor 및 Graph 테스트 전체 정리
- [x] Agent Router
- [x] Agent Registry
- [x] BaseAgent 추상 클래스
- [x] AgentExecutionResult
- [x] Agent Dependency Injection
- [x] Agent 실행 성공 처리
- [x] Agent 실행 실패 처리
- [x] Agent 간 output_refs → input_refs 전달
- [x] Execution Plan 입출력 참조 기록
- [x] ResourceManager 및 Semaphore 적용
- [x] 비동기 Video Analysis 파이프라인
- [x] AnalysisCache 구현
- [x] Audio / Visual / Intelligence 캐싱
- [x] Atomic Write 및 캐시 예외 처리
- [x] Keyframe 이미지 리사이징 시도

### Phase 2. Agent Implementation

- [ ] Video Editing Agent
- [ ] Content Agent
- [ ] Publishing Agent
- [ ] Agent별 Service / Tool 연결
- [ ] Agent 간 Input / Output Reference 연결

### Phase 3. Execution Reliability

- [ ] Agent 실패 처리
- [ ] 재시도 정책
- [ ] Timeout 처리
- [ ] 실행 로그 및 추적
- [ ] LangGraph Checkpointer
- [ ] 중단된 작업 복구
- [ ] 사용자 승인 및 재개 처리

### Phase 4. Editing & Timeline

- [ ] Timeline Domain 설계
- [ ] 비파괴 편집 명세
- [ ] Scene Selection
- [ ] Clip Ordering
- [ ] Audio / Video Synchronization
- [ ] Timeline Validation
- [ ] AI 기반 편집 계획 생성

### Phase 5. Rendering & Export

- [ ] FFmpeg Rendering Pipeline
- [ ] Render Job 관리
- [ ] Background Processing
- [ ] Progress Tracking
- [ ] Export Presets
- [ ] Shorts / Reels / TikTok 포맷 지원

### Phase 6. Frontend Editor

- [ ] 프로젝트 대시보드
- [ ] 영상 업로드 UI
- [ ] 분석 결과 UI
- [ ] AI 편집 요청 UI
- [ ] Timeline Editor
- [ ] Preview Player
- [ ] Rendering Progress
- [ ] Export UI

### Phase 7. Publishing

- [ ] 플랫폼별 메타데이터 생성
- [ ] YouTube 연동
- [ ] Instagram 연동
- [ ] TikTok 연동
- [ ] 게시 상태 관리

---

## 14. Development Direction

현재는 개별 Agent의 실제 기능을 구현하기 전에 전체 작업 흐름을 안정화하는 단계입니다.

우선순위는 다음과 같습니다.

1. Supervisor가 사용자 요청을 올바르게 분석하는지 검증
2. Execution Plan에 따라 Agent가 순차적으로 실행되는지 검증
3. 각 Agent의 결과가 GraphState에 정상적으로 누적되는지 검증
4. Agent 실패 및 재시도 처리
5. 기존 영상 분석 기능과 Video Analysis Agent 연결
6. Editing Agent를 통해 Timeline 생성

**최종 목표는 사용자가 영상과 자연어 요청을 입력하면, AI가 분석 결과를 활용해 편집 계획을 생성하고 실제 편집 및 렌더링까지 수행하는 통합 영상 제작 환경을 만드는 것입니다.**
