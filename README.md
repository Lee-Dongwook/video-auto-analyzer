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
| Video Processing   | FFmpeg, PySceneDetect       |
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

현재 프로젝트에서 사용 중인 모델 설정은 다음과 같습니다.

| Purpose                 | Model              |
| ----------------------- | ------------------ |
| Decision / LLM Analysis | `qwen2.5-coder:7b` |
| Vision Analysis         | `qwen2.5vl:3b`     |

모델 설정은 환경변수 및 애플리케이션 설정을 통해 관리합니다.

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

| Agent                | Responsibility                  | Current Status |
| -------------------- | ------------------------------- | -------------- |
| Video Analysis Agent | 영상 분석 및 분석 결과 활용     | 기본 연결 구현 |
| Video Editing Agent  | 편집 계획 및 Timeline 구성      | Placeholder    |
| Content Agent        | 제목, 설명, 자막 등 콘텐츠 생성 | Placeholder    |
| Publishing Agent     | 플랫폼별 게시 준비 및 게시      | Placeholder    |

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
- Resource Management
- Analysis Cache

---

## 4. Video Processing Pipeline

기존에 구현한 영상 분석 기능을 재사용합니다.

분석 기능은 콘텐츠 추천을 위한 별도 기능이 아니라, 원본 영상을 재구성하고 편집하기 위한 기반 데이터를 확보하는 과정입니다.

| Component             | Responsibility                                        |
| --------------------- | ----------------------------------------------------- |
| Metadata Extraction   | 영상 길이, 해상도, FPS, 코덱 등 추출                  |
| Scene Detection       | 영상의 장면 구간 추출                                 |
| Keyframe Extraction   | 장면을 대표하는 이미지 추출                           |
| Audio Extraction      | 원본 영상에서 오디오 추출                             |
| Audio Transcription   | 오디오를 텍스트로 변환                                |
| Visual Analysis       | 장면의 시각적 요소 분석                               |
| Context Building      | 추출된 분석 데이터를 통합                             |
| Intelligence Analysis | 통합 데이터를 바탕으로 영상의 의미와 활용 가능성 분석 |

### Processing Strategy

```mermaid
flowchart TD
    A[Source Video] --> B[Metadata Extraction]
    A --> C[Scene Detection]
    A --> D[Audio Extraction]

    C --> E[Keyframe Extraction]
    E --> F[Visual Analysis]
    D --> G[Audio Transcription]

    F --> H[Context Building]
    G --> H
    H --> I[Intelligence Analysis]
    I --> J[Analysis Results]
```

### Scene Detection

PySceneDetect의 `ContentDetector`를 활용해 장면 전환을 감지합니다.

현재 적용 사항:

- `ContentDetector` 기반 Scene Detection
- `threshold` 및 `min_scene_len` 설정
- `save_images()`를 활용한 Keyframe 추출
- 장면별 Keyframe 파일 저장
- `scene.json` Manifest 생성
- Keyframe 이미지 크기 제한 설정
- `frame_skip`을 통한 프레임 처리 간격 조정

Keyframe 파일과 Manifest는 영상 ID를 기준으로 관리합니다.

```text
storage/
└── keyframes/
    └── {video_id}/
        ├── scene 001.jpg
        ├── scene 002.jpg
        ├── scene 003.jpg
        ├── scene.json
        └── visual_analysis.json
```

### Analysis Storage

분석 결과는 영상 ID를 기준으로 저장합니다.

```text
storage/
├── videos/
│   └── {video_id}.mp4
│
├── audio/
│   ├── {video_id}.wav
│   └── {video_id}.json
│
├── keyframes/
│   └── {video_id}/
│       ├── scene 001.jpg
│       ├── scene.json
│       └── visual_analysis.json
│
└── analysis/
    ├── cache/
    │   └── {cache_key}.json
    │
    └── {video_id}/
        ├── metadata.json
        ├── scenes.json
        ├── visual_analysis.json
        ├── transcription.json
        └── intelligence.json
```

각 처리 결과는 Storage에 저장하고, 이후 Agent가 결과를 참조할 수 있도록 ID 기반으로 관리합니다.

기존 분석 기능을 중복 구현하지 않고 Agent와 연결하는 것이 기본 원칙입니다.

---

## 5. Runtime & Resource Management

영상 분석은 CPU, 메모리, GPU 및 로컬 LLM 자원을 함께 사용합니다.

따라서 개별 처리 속도뿐 아니라 여러 분석 작업이 동시에 실행될 때의 자원 사용량을 제어해야 합니다.

### ResourceManager

파일:

`backend/app/core/runtime/resource_manager.py`

현재 ResourceManager는 Semaphore를 활용해 작업 유형별 동시 실행 수를 제한합니다.

| Resource Slot  | Responsibility                    |
| -------------- | --------------------------------- |
| `media_slot()` | Metadata 및 Media Processing      |
| `ai_slot()`    | Visual / Audio Analysis           |
| `llm_slot()`   | Intelligence Analysis 및 LLM 작업 |

현재 로컬 환경 설정:

```env
EXECUTION_PROFILE=local
MAX_MEDIA_WORKERS=1
MAX_AI_WORKERS=1
MAX_LLM_CONCURRENCY=1
FFMPEG_THREADS=2
ENABLE_ANALYSIS_CACHE=true
```

설정은 `backend/app/core/config.py`에서 관리합니다.

### Async Processing

비동기 파이프라인은 `asyncio.to_thread()`를 활용해 동기식 CPU 및 I/O 작업을 별도 스레드에서 실행합니다.

```python
async with resource_manager.media_slot():
    metadata = await asyncio.to_thread(
        self.get_video_metadata,
        video_id,
    )
```

이 구조의 목적은 다음과 같습니다.

- FastAPI 및 Async Runtime의 이벤트 루프 블로킹 방지
- 작업 유형별 동시 실행 수 제한
- 분석 단계별 실행 흐름 관리

`asyncio.to_thread()` 자체가 개별 CPU 연산량을 줄여주는 것은 아닙니다. 실제 처리 시간 개선은 프레임 샘플링, 이미지 크기, 모델 선택 및 하드웨어 활용 등을 통해 별도로 검증해야 합니다.

---

## 6. Analysis Cache

파일:

`backend/app/core/runtime/analysis_cache.py`

동일한 영상에 대해 분석을 반복 수행하지 않도록 파일 해시 기반 캐싱을 적용합니다.

### Cache Key

Cache Key는 다음 정보를 조합해 생성합니다.

```python
key_data = {
    "video_hash": file_hash.hexdigest(),
    "stage": stage,
    "version": version,
}
```

- `video_hash`: 원본 영상의 SHA-256
- `stage`: 분석 단계
- `version`: 모델 또는 분석 설정 버전

Intelligence Analysis는 Visual / Audio 분석 결과의 해시도 추가로 반영합니다.

### Cache Strategy

| Analysis Stage        | Cache Strategy                              |
| --------------------- | ------------------------------------------- |
| Metadata              | 원본 영상 해시 기반                         |
| Scene Detection       | 원본 영상 해시 + Detection 설정             |
| Visual Analysis       | 원본 영상 해시 + Vision Model               |
| Audio Transcription   | 원본 영상 해시 + LLM Model                  |
| Intelligence Analysis | 원본 영상 해시 + 모델 + 입력 분석 결과 해시 |

### Cache Reliability

현재 적용 사항:

- JSON 기반 Cache Storage
- Cache Miss 처리
- 손상된 JSON Cache 무시
- Cache 활성화 여부 설정
- 임시 파일 기반 Atomic Write
- `Path.replace()`를 통한 최종 파일 교체
- Scene Detection Cache Hit 시 Keyframe 파일 존재 여부 검증
- Scene Detection Cache Hit / Miss 로그 기록

캐시가 존재하더라도 필요한 Keyframe 파일 또는 Manifest가 없으면 캐시를 무효화하고 다시 분석합니다.

---

## 7. Supervisor & LangGraph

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

### 7.1 GraphState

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

### 7.2 Task Status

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

### 7.3 Agent Status

```python
AgentStatus = Literal[
    "pending",
    "running",
    "completed",
    "failed",
]
```

### 7.4 Execution Plan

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

## 8. Decision Provider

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

실제 모델명은 환경 설정과 설치된 Ollama 모델에 맞춰 관리합니다.

향후 다른 LLM Provider를 추가하더라도 Supervisor의 핵심 로직을 변경하지 않도록 설계합니다.

현재 범위에서는 외부 Hosted Model 사용을 제외하고 로컬 Ollama를 기본 Provider로 사용합니다.

---

## 9. Supervisor Decision Schema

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

## 10. Agent Execution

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

실제 등록 구현은 Registry의 `create_agent_registry()`를 통해 구성합니다.

### Agent Implementation Status

| Agent          | Current Implementation                 |
| -------------- | -------------------------------------- |
| Video Analysis | 실제 VideoService 분석 파이프라인 연결 |
| Video Editing  | Placeholder                            |
| Content        | Placeholder                            |
| Publishing     | Placeholder                            |

Video Analysis Agent는 기존 `VideoService.analyze_video_async()`를 호출해 분석을 수행합니다.

기존 Scene Detection, Audio Extraction, Transcription, Visual Analysis 및 Intelligence Analysis를 재사용하며, Agent 내부에 동일한 기능을 중복 구현하지 않습니다.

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

Agent 실행 결과는 `GraphState.agent_results`에 누적합니다.

실제 분석 데이터는 저장소에 보관하고 `output_refs`로 연결합니다.

---

## 11. Graph Builder & Router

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

### LangGraph Studio

LangGraph CLI를 통해 Graph를 로컬에서 실행하고 시각화하는 환경을 구성합니다.

현재 개발 환경은 Python 3.11 및 `langgraph-cli[inmem]` 기반입니다.

Studio 실행과 실제 영상 분석 테스트는 별도로 검증해야 합니다.

---

## 12. Error Handling & Execution Reliability

현재 VideoService의 비동기 분석 파이프라인에는 단계별 오류 기록이 적용되어 있습니다.

### Error Recording

파일:

`backend/app/domains/video/service.py`

`_save_analysis_error()`를 통해 분석 단계에서 발생한 예외를 저장합니다.

저장 위치:

```text
storage/
└── analysis/
    └── {video_id}/
        └── errors.json
```

기록 정보:

```json
{
  "errors": [
    {
      "stage": "scene_detection",
      "error_type": "HTTPException",
      "message": "Scene detection failed."
    }
  ]
}
```

### Error Recording Stages

| Stage                 | Recorded Name           |
| --------------------- | ----------------------- |
| Metadata              | `metadata`              |
| Scene Detection       | `scene_detection`       |
| Visual Analysis       | `visual_analysis`       |
| Audio Analysis        | `audio_analysis`        |
| Intelligence Analysis | `intelligence_analysis` |

현재 동작:

1. 분석 단계에서 예외 발생
2. `errors.json`에 오류 정보 기록
3. 예외 재발생
4. 이후 분석 단계 실행 중단

오류를 기록하더라도 실패한 작업을 성공으로 처리하지 않습니다.

현재 구현은 오류 기록 단계이며, 자동 재시도, 작업 재개, 중단된 작업 복구 기능은 아직 구현 대상입니다.

---

## 13. Current Project Structure

현재 대화에서 확인된 주요 파일과 구현 대상입니다.

```text
ai-video-platform/
│
├── backend/
│   └── app/
│       ├── core/
│       │   ├── __init__.py
│       │   ├── config.py
│       │   ├── state.py
│       │   ├── schemas.py
│       │   ├── supervisor.py
│       │   │
│       │   ├── runtime/
│       │   │   ├── resource_manager.py
│       │   │   └── analysis_cache.py
│       │   │
│       │   ├── decision/
│       │   │   ├── __init__.py
│       │   │   ├── base.py
│       │   │   └── ollama.py
│       │   │
│       │   ├── agents/
│       │   │   ├── base.py
│       │   │   ├── registry.py
│       │   │   └── video_analysis.py
│       │   │
│       │   └── graph/
│       │       ├── __init__.py
│       │       ├── builder.py
│       │       ├── router.py
│       │       └── studio.py
│       │
│       ├── domains/
│       │   └── video/
│       │       ├── audio_extractor.py
│       │       ├── audio_transcriber.py
│       │       ├── context_builder.py
│       │       ├── intelligence_analyzer.py
│       │       ├── scene_detector.py
│       │       ├── schemas.py
│       │       ├── service.py
│       │       └── visual_analyzer.py
│       │
│       └── infrastructure/
│           ├── llm/
│           └── vision/
│
├── tests/
│   └── core/
│       └── test_graph_builder.py
│
├── langgraph.json
├── pyproject.toml
└── README.md
```

위 구조는 현재 확인된 주요 파일 중심이며, 전체 디렉터리 구조를 의미하지는 않습니다.

---

## 14. Testing

테스트는 pytest와 pytest-asyncio 기반으로 작성합니다.

### Test Strategy

실제 LLM을 호출하지 않고 Fake Decision Provider 및 Fake Agent를 주입해 Graph 실행 로직을 검증합니다.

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

주요 검증 범위:

| Test Area             | Purpose                          |
| --------------------- | -------------------------------- |
| Supervisor Execution  | 요청 분석 및 실행 계획 생성 검증 |
| Agent Execution Order | Agent 실행 순서 검증             |
| Agent Status          | 실행 상태 갱신 검증              |
| Agent Failure         | Agent 실패 처리 검증             |
| Multi-Agent Flow      | 여러 Agent의 순차 실행 검증      |
| Dependency Injection  | Fake Agent 및 Provider 주입 검증 |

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

실제 영상 처리 및 Ollama 모델 실행은 단위 테스트와 별도의 통합 테스트로 검증합니다.

---

## 15. Architecture Principles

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

### 7. Resource-aware Execution

로컬 실행 환경의 CPU, 메모리 및 AI 추론 자원을 고려해 작업 동시성을 제어합니다.

### 8. Observable Execution

분석 및 Agent 실행 과정에서 단계별 상태, 결과 참조 및 오류를 추적할 수 있도록 설계합니다.

---

## 16. Development Roadmap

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
- [x] Supervisor 및 Graph 테스트 정리
- [x] BaseAgent 추상 클래스
- [x] AgentExecutionResult
- [x] Agent Dependency Injection
- [x] Agent 실행 성공 및 실패 처리
- [x] Agent 간 output_refs → input_refs 전달
- [x] Execution Plan 입출력 참조 기록
- [x] ResourceManager 및 Semaphore 적용
- [x] 비동기 Video Analysis 파이프라인
- [x] AnalysisCache 구현
- [x] Metadata / Visual / Intelligence 캐싱
- [x] Scene Detection 캐싱
- [x] Atomic Write 및 캐시 예외 처리
- [x] PySceneDetect `save_images()` 기반 Keyframe 추출
- [x] Keyframe 이미지 크기 제한 설정
- [x] Scene Detection Cache Hit / Miss 로그
- [x] 동기식·비동기식 파이프라인 결과 생성 로직 통합
- [x] 비동기 분석 단계별 오류 기록

### Phase 2. Agent Implementation

- [x] Video Analysis Agent 기본 연결
- [ ] Video Editing Agent
- [ ] Content Agent
- [ ] Publishing Agent
- [ ] Agent별 Service / Tool 연결
- [ ] Agent 간 Input / Output Reference 연결 고도화

### Phase 3. Execution Reliability

- [x] 분석 단계별 오류 기록
- [ ] Agent 실패 처리 정책 고도화
- [ ] 재시도 정책
- [ ] Timeout 처리 및 단계별 제한
- [ ] 실행 로그 및 추적
- [ ] LangGraph Checkpointer
- [ ] 중단된 작업 복구
- [ ] 사용자 승인 및 재개 처리
- [ ] 분석 단계별 진행 상태 저장
- [ ] 실제 영상 기반 통합 테스트

### Phase 4. Editing & Timeline

- [x] Timeline Domain 설계
- [x] 비파괴 편집 명세
- [ ] Scene Selection
- [ ] Clip Ordering
- [ ] Audio / Video Synchronization
- [x] Timeline Validation
- [x] Timeline CRUD API
- [x] Track 생성 및 관리
- [x] Clip 추가 및 삭제
- [x] Clip 이동 및 겹침 검증
- [x] Scene Manifest 기반 Timeline 생성
- [ ] Timeline 영속성 및 DB 저장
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

## 17. Current Development Status

현재 프로젝트는 **Core Architecture 및 Video Analysis Pipeline의 기반 구현을 마치고, 실행 안정성과 실제 분석 성능을 검증해야 하는 단계**입니다.

### Implemented

- LangGraph 기반 Supervisor 및 Agent Orchestration
- DecisionProvider 추상화 및 Ollama 연동
- Agent Registry 및 Dependency Injection
- Video Analysis Agent와 기존 VideoService 연결
- Scene / Audio / Visual / Intelligence 분석 구성
- ResourceManager 기반 동시성 제어
- AnalysisCache 및 원자적 캐시 파일 저장
- Scene Detection 캐싱 및 Keyframe 추출 개선
- 비동기 분석 파이프라인
- 단계별 오류 기록

### Not Yet Verified / Implemented

- 실제 영상 기준 전체 분석 시간 측정
- CPU / Memory 사용량 측정
- Cache Hit에 따른 성능 개선 수치
- 장시간 영상에서의 Scene Detection 정확도
- LangGraph Studio를 통한 실제 영상 분석 실행 검증
- Audio Cache 저장 경로 및 전체 캐시 동작 검증
- 자동 재시도 및 중단 작업 복구
- Timeline 기반 편집 기능
- 실제 렌더링 및 Export

성능 최적화 여부는 코드 적용만으로 판단하지 않고, 동일한 영상과 동일한 실행 환경에서 측정한 결과를 기준으로 판단합니다.

---

## 18. Development Direction

현재 우선순위는 다음과 같습니다.

1. 실제 영상 하나를 대상으로 전체 분석 파이프라인 실행
2. 분석 단계별 실행 시간 및 병목 측정
3. CPU / Memory 사용량 측정
4. Cache Miss와 Cache Hit 실행 시간 비교
5. 분석 결과 파일 및 오류 기록 검증
6. LangGraph Studio에서 Supervisor 및 Video Analysis Agent 실행 검증
7. Agent 실패 및 재시도 정책 구현
8. Video Editing Agent 구현
9. Timeline Domain 설계 및 AI 편집 계획 생성

**최종 목표는 사용자가 영상과 자연어 요청을 입력하면, AI가 원본 영상의 분석 결과를 활용해 편집 계획을 생성하고, Timeline을 구성한 뒤 실제 편집 및 렌더링까지 수행하는 통합 영상 제작 환경을 만드는 것입니다.**
