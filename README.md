# AI Video Platform

AI 기반 영상 분석 및 편집 플랫폼입니다. 원본 영상을 분석하고, 추출된 데이터를 바탕으로 편집 계획과 Timeline을 생성한 뒤, FFmpeg로 렌더링해 플랫폼별 영상 콘텐츠로 내보내는 것을 목표로 합니다.

단순한 영상 콘텐츠 추천 도구가 아니라 **영상의 분석부터 재구성, 편집, 렌더링, 게시까지 연결하는 AI-powered Video Production Platform**을 지향합니다.

---

## 1. Project Overview

### Goals

- 원본 영상 업로드 및 미디어 데이터 추출
- 영상의 장면(Scene), 오디오(Audio), 시각 정보(Visual) 분석
- 분석 결과를 시간축 기반으로 통합하는 Multimodal Context Fusion
- 통합 데이터를 바탕으로 영상의 의미와 주요 이벤트 분석
- AI 기반 편집 계획(Editing Plan) 생성
- Timeline 기반 비파괴 편집
- FFmpeg 기반 영상 렌더링 및 내보내기
- YouTube Shorts, Instagram Reels, TikTok 등 플랫폼별 콘텐츠 제작 및 게시

### Core Workflow

```mermaid
flowchart TD
    A[Upload Source Video] --> B[Media Processing]
    B --> C[Video Analysis]
    C --> D[Multimodal Context Fusion]
    D --> E[Video Intelligence Analysis]
    E --> F[Supervisor]
    F --> G[Agent Execution]
    G --> H[AI Editing Planner]
    H --> I[Timeline Generation]
    I --> J[User Review]
    J --> K[Rendering Job]
    K --> L[Export]
    L --> M[Publishing]
```

---

## 2. Tech Stack

| Category              | Technology                                      |
| --------------------- | ----------------------------------------------- |
| Backend               | Python 3.11, FastAPI                            |
| AI Orchestration      | LangGraph (+ SQLite Checkpointer)               |
| LLM Integration       | LangChain Core, LangChain Ollama                |
| Local LLM             | Ollama                                          |
| Data Validation       | Pydantic, pydantic-settings                     |
| Video Processing      | FFmpeg, PySceneDetect (OpenCV)                  |
| Speech Recognition    | faster-whisper                                  |
| Task Queue            | Celery + Redis                                  |
| Database              | PostgreSQL 17, SQLAlchemy 2, psycopg 3, Alembic |
| Frontend              | React 19, Vite, TypeScript                      |
| Styling               | Tailwind CSS 4                                  |
| Server / Client State | TanStack Query / Zustand                        |
| Package Management    | uv (Python), pnpm workspace (Frontend)          |
| Lint / Test           | Ruff, pytest, pytest-asyncio                    |
| Infra                 | Docker, Docker Compose, GitHub Actions          |

### Local LLM

외부 유료 API에 의존하지 않고 로컬 Ollama 모델을 기본 Provider로 사용합니다.

| Purpose                          | Model              | 설정 위치                                             |
| -------------------------------- | ------------------ | ----------------------------------------------------- |
| LLM Analysis (`LLM_MODEL`)       | `qwen2.5-coder:7b` | `backend/app/core/config.py`                          |
| Vision Analysis (`VISION_MODEL`) | `qwen2.5vl:3b`     | `backend/app/core/config.py`                          |
| Supervisor Decision              | `qwen2.5:7b`       | `backend/app/core/decision/ollama.py` 기본값          |
| Chat Response                    | `qwen2.5:7b`       | `backend/app/domains/chat/providers/ollama.py` 기본값 |

실제 실행 환경에 해당 모델이 설치되어 있어야 합니다 (`ollama pull <model>`).

---

## 3. Getting Started

### Requirements

- Python 3.11 (`.python-version`), [uv](https://docs.astral.sh/uv/)
- FFmpeg / ffprobe
- Ollama (로컬 LLM)
- Redis, PostgreSQL (또는 Docker Compose)
- Node.js 24 + pnpm (Frontend)

### Environment

```bash
cp .env.example .env
```

주요 환경변수 (`backend/app/core/config.py`):

| Variable                                                       | Default                                                          |
| -------------------------------------------------------------- | ---------------------------------------------------------------- |
| `LLM_PROVIDER` / `LLM_MODEL`                                   | `ollama` / `qwen2.5-coder:7b`                                    |
| `VISION_MODEL`                                                 | `qwen2.5vl:3b`                                                   |
| `OLLAMA_BASE_URL`                                              | `http://localhost:11434`                                         |
| `EXECUTION_PROFILE`                                            | `local`                                                          |
| `MAX_MEDIA_WORKERS` / `MAX_AI_WORKERS` / `MAX_LLM_CONCURRENCY` | `1` / `1` / `1`                                                  |
| `FFMPEG_THREADS`                                               | `2`                                                              |
| `ENABLE_ANALYSIS_CACHE`                                        | `true`                                                           |
| `CELERY_BROKER_URL`                                            | `redis://localhost:6379/0`                                       |
| `CELERY_RESULT_BACKEND`                                        | `redis://localhost:6379/1`                                       |
| `DATABASE_URL`                                                 | `postgresql+psycopg://postgres:postgres@localhost:5432/ai_video` |
| `CHECKPOINT_DB_PATH`                                           | `storage/checkpoints.sqlite`                                     |

### Run with Docker Compose

```bash
docker compose up --build
```

| Service            | Description                               |
| ------------------ | ----------------------------------------- |
| `backend`          | FastAPI (`:8000`)                         |
| `postgres`         | PostgreSQL 17 (`:5432`, DB `ai_video`)    |
| `redis`            | Celery Broker / Result Backend            |
| `worker-analysis`  | Celery Worker (`analysis`, `default` 큐)  |
| `worker-rendering` | Celery Worker (`rendering`, `default` 큐) |

### Run Locally

```bash
make install          # uv sync --all-groups
make run              # uvicorn app.main:app --reload
make studio           # langgraph dev (LangGraph Studio)
```

Celery Worker:

```bash
uv run celery -A app.infrastructure.queue.celery_app:celery_app worker -Q analysis,rendering,default --concurrency=1
```

Frontend:

```bash
pnpm install
pnpm --filter ./frontend/apps/web dev
```

`VITE_API_BASE_URL`로 Backend 주소를, `VITE_USE_MOCK=true`로 Mock API 사용 여부를 지정합니다.

### Make Targets

| Target    | Command                            |
| --------- | ---------------------------------- |
| `install` | `uv sync --all-groups`             |
| `run`     | `uvicorn app.main:app --reload`    |
| `test`    | `pytest`                           |
| `lint`    | `ruff check backend tests`         |
| `format`  | `ruff check --fix` + `ruff format` |
| `check`   | lint + format check + test         |
| `studio`  | `langgraph dev`                    |
| `clean`   | 캐시 및 가상환경 삭제              |

---

## 4. System Architecture

```mermaid
flowchart TB
    API[Application / API Layer]
    ORCH[Orchestration Layer]
    AGENT[Agent & Tool Layer]
    DOMAIN[Domain Layer]
    INFRA[Infrastructure Layer]

    API --> ORCH
    API --> DOMAIN
    ORCH --> AGENT
    AGENT --> DOMAIN
    DOMAIN --> INFRA
```

### Application / API Layer

FastAPI 기반 HTTP API (`backend/app/main.py`, `backend/app/api/v1/router.py`).

- 모든 도메인 라우터는 `/api/v1` 아래에 등록
- Middleware: `RequestIDMiddleware`, `RequestLoggingMiddleware`, `SecurityHeadersMiddleware`, CORS
- 공통 예외 처리: `core/exception_handlers.py` (HTTP / Validation / Unhandled → `ErrorResponse`)
- Lifespan: SQLite Checkpointer 초기화 후 LangGraph Graph 및 `GraphRunner`를 `app.state`에 등록

### Orchestration Layer

LangGraph 기반 Supervisor가 사용자 요청을 분석하고 Agent 실행 순서를 조율합니다.

- 사용자 요청 분석 및 Intent 분류
- `depends_on`을 포함한 Execution Plan 생성
- Agent 실행 후 Evaluate Node에서 다음 Agent 결정
- 실행 상태 Checkpoint 저장 및 조회

### Agent & Tool Layer

| Agent          | Responsibility                  | Current Status                              |
| -------------- | ------------------------------- | ------------------------------------------- |
| Video Analysis | 영상 분석 파이프라인 실행       | VideoService 분석 파이프라인 연결           |
| Video Editing  | Scene 분석 결과 → Timeline 생성 | TimelineService 연결 (`timeline:{id}` 출력) |
| Content        | 제목, 설명, 자막 등 콘텐츠 생성 | Placeholder                                 |
| Publishing     | 플랫폼별 게시 준비 및 게시      | Placeholder                                 |

Agent는 판단과 작업 조율을 담당하고, 실제 영상 처리나 렌더링 같은 결정적 작업은 Service / Tool / FFmpeg에 위임합니다.

### Domain Layer

| Domain              | Path                                     |
| ------------------- | ---------------------------------------- |
| Video (분석)        | `domains/video/`                         |
| Context             | `domains/video/context/`                 |
| Editing             | `domains/video/editing/`                 |
| Production Pipeline | `domains/video/pipeline/`, `converters/` |
| Timeline            | `domains/timeline/`                      |
| Rendering (Job)     | `domains/rendering/`                     |
| Rendering (FFmpeg)  | `domains/video/rendering/`               |
| Jobs                | `domains/jobs/`                          |
| Execution           | `domains/execution/`                     |
| Chat                | `domains/chat/`                          |
| Content             | `domains/content/`                       |

### Infrastructure Layer

| Component    | Path                       | Description                                           |
| ------------ | -------------------------- | ----------------------------------------------------- |
| LLM          | `infrastructure/llm/`      | `BaseLLMProvider`, Ollama Provider, Factory           |
| Vision       | `infrastructure/vision/`   | Ollama Vision Provider                                |
| Database     | `infrastructure/database/` | SQLAlchemy `Base`, Engine/Session Factory, Model 등록 |
| Queue        | `infrastructure/queue/`    | Celery App, `JobTask` 기반 Task                       |
| FFmpeg       | `infrastructure/ffmpeg/`   | Command Builder, `FFmpegRunner`, 예외 계층            |
| Runtime      | `core/runtime/`            | ResourceManager, AnalysisCache                        |
| Checkpointer | `core/lifespan.py`         | `AsyncSqliteSaver`                                    |

---

## 5. API Reference

루트 `/health`를 제외한 모든 경로는 `/api/v1` 기준입니다.

| Method              | Path                                                         | Description                             |
| ------------------- | ------------------------------------------------------------ | --------------------------------------- |
| `GET`               | `/health`, `/api/v1/health/live`, `/api/v1/health/ready`     | Health Check                            |
| `POST`              | `/videos`                                                    | 영상 업로드                             |
| `GET`               | `/videos/{video_id}/metadata`                                | 메타데이터 추출                         |
| `POST`              | `/videos/{video_id}/scenes`                                  | Scene Detection                         |
| `POST`              | `/videos/{video_id}/visual-analysis`                         | Visual Analysis                         |
| `POST`              | `/videos/{video_id}/audio-analysis`                          | Audio 추출 및 Transcription             |
| `POST`              | `/videos/{video_id}/intelligence`                            | Video Intelligence Analysis             |
| `POST`              | `/videos/{video_id}/analysis`                                | 비동기 분석 Job 생성 (Celery)           |
| `POST`              | `/videos/{video_id}/produce`                                 | Editing Plan 생성 → Timeline 저장       |
| `POST`              | `/timelines`, `/timelines/from-scenes`                       | Timeline 생성                           |
| `GET/PATCH/DELETE`  | `/timelines/{timeline_id}`                                   | Timeline 조회 / 수정 / 삭제             |
| `PATCH`             | `/timelines/{timeline_id}/name`                              | Timeline 이름 변경                      |
| `POST/DELETE/PATCH` | `/timelines/{id}/tracks[/{track_id}[/reorder]]`              | Track 추가 / 삭제 / 순서 변경           |
| `POST/DELETE`       | `/timelines/{id}/tracks/{track_id}/clips[/{clip_id}]`        | Clip 추가 / 삭제                        |
| `PATCH`             | `.../clips/{clip_id}/move`, `/trim`, `/reorder`, `/transfer` | Clip 이동 / Trim / 순서 / Track 이동    |
| `POST`              | `.../clips/{clip_id}/split`                                  | Clip 분할                               |
| `POST`              | `/rendering`                                                 | Timeline 렌더링 Job 생성 (Celery)       |
| `GET`               | `/rendering/{render_job_id}`                                 | Render Job 조회                         |
| `GET`               | `/rendering/projects/{project_id}`                           | 프로젝트별 Render Job 목록              |
| `POST`              | `/rendering/{render_job_id}/start`                           | Render Job 상태를 `processing`으로 전환 |
| `POST` / `GET`      | `/jobs/demo`, `/jobs/{job_id}`                               | Demo Job 생성 / Job 조회                |
| `POST`              | `/queue/health`                                              | Celery ping Job                         |
| `GET`               | `/queue/tasks/{task_id}`                                     | Celery Task 상태                        |
| `GET`               | `/queue/jobs`, `/queue/jobs/{job_id}`                        | Job 목록 / 조회                         |
| `POST`              | `/queue/jobs/{job_id}/cancel`                                | Job 취소                                |
| `POST`              | `/executions`                                                | LangGraph Workflow 실행                 |
| `GET`               | `/executions/{thread_id}`                                    | Checkpoint 기반 실행 상태 조회          |
| `POST`              | `/chat/messages`                                             | Chat 메시지                             |
| `POST`              | `/content/titles`                                            | 제목 생성                               |

전체 스키마는 서버 실행 후 `/docs` (Swagger UI)에서 확인할 수 있습니다.

---

## 6. Video Processing Pipeline

기존에 구현한 영상 분석 기능을 재사용하며, 분석 결과는 원본 영상을 재구성하고 편집하기 위한 기반 데이터입니다.

| Component             | Responsibility                                        |
| --------------------- | ----------------------------------------------------- |
| Upload Validation     | 확장자 / 크기 / Content-Type / 파일 시그니처 검증     |
| Metadata Extraction   | 영상 길이, 해상도, FPS, 코덱 등 추출                  |
| Scene Detection       | PySceneDetect `ContentDetector` 기반 장면 구간 추출   |
| Keyframe Extraction   | 장면을 대표하는 이미지 추출                           |
| Audio Extraction      | 원본 영상에서 오디오 추출                             |
| Audio Transcription   | faster-whisper 기반 음성 인식                         |
| Visual Analysis       | Vision 모델 기반 장면의 시각적 요소 분석              |
| Context Fusion        | 추출된 분석 데이터를 시간축으로 통합                  |
| Intelligence Analysis | 통합 데이터를 바탕으로 영상의 의미와 주요 이벤트 분석 |

```mermaid
flowchart TD
    A[Source Video] --> B[Metadata Extraction]
    A --> C[Scene Detection]
    A --> D[Audio Extraction]

    C --> E[Keyframe Extraction]
    E --> F[Visual Analysis]
    D --> G[Audio Transcription]

    F --> H[Multimodal Context Fusion]
    G --> H
    C --> H

    H --> I[Video Intelligence Analysis]
    I --> J[Editing Planner]
    J --> K[Timeline]
```

### 6.1 Upload Security

- `core/security/file_validator.py`: 허용 확장자(`mp4`, `mov`, `webm`), 최대 500MB, Content-Type, Magic Number, ffprobe 기반 영상 검증, 파일명 Sanitize
- `core/security/path_validator.py`: Storage 경로 이탈(Path Traversal) 방지

### 6.2 Scene Detection

- `ContentDetector` 기반, `threshold` / `min_scene_len` / `frame_skip` 설정
- `save_images()`로 장면별 Keyframe 저장 및 이미지 크기 제한
- Scene Manifest(`scene.json`) 생성

### 6.3 Analysis Storage

```text
storage/
├── videos/{video_id}.mp4
├── audio/{video_id}.wav, {video_id}.json
├── keyframes/{video_id}/
│   ├── scene 001.jpg ...
│   ├── scene.json
│   └── visual_analysis.json
├── analysis/
│   ├── cache/{cache_key}.json
│   └── {video_id}/
│       ├── metadata.json
│       ├── scenes.json
│       ├── visual_analysis.json
│       ├── transcription.json
│       ├── intelligence.json
│       └── errors.json
└── checkpoints.sqlite
```

### 6.4 Multimodal Context Fusion

`backend/app/domains/video/context/` (`schemas.py`, `fusion.py`, `builder.py`)

| Model                 | Responsibility               |
| --------------------- | ---------------------------- |
| `UnifiedVideoContext` | 영상 전체의 통합 문맥        |
| `VideoContextSegment` | Scene 단위의 시간축 문맥     |
| `VisualContext`       | 장면의 시각적 분석 결과      |
| `TranscriptContext`   | 음성 인식 및 Transcript 정보 |
| `EvidenceReference`   | 분석 데이터의 출처 참조      |

- `TemporalFusionEngine`: Scene을 기준 타임라인으로 사용해 Visual Analysis(Scene 번호)와 Transcript(시간 겹침 `segment_start < scene_end and segment_end > scene_start`)를 연결하고 Semantic Tags / Evidence Reference를 구성
- `UnifiedContextBuilder`: Storage의 `metadata.json`, `scenes.json`(필수)과 `visual_analysis.json`, `transcription.json`(선택)을 읽어 통합 문맥 생성

### 6.5 Video Intelligence Analysis

`backend/app/domains/video/intelligence_analyzer.py`

`UnifiedVideoContext`를 입력으로 주요 주제, 요약, 시간별 주요 이벤트(`KeyEvent`)를 분석합니다.

| Field           | Description                   |
| --------------- | ----------------------------- |
| `title`         | 이벤트 제목                   |
| `description`   | 이벤트 설명                   |
| `start_seconds` | 이벤트 시작 시간              |
| `end_seconds`   | 이벤트 종료 시간              |
| `event_type`    | visual / audio / multimodal   |
| `importance`    | 중요도 (1~5)                  |
| `evidence_refs` | 이벤트를 뒷받침하는 근거 참조 |

이벤트는 영상 길이 범위, Scene 타임라인과의 겹침, Evidence Reference 존재 및 실제 타임라인 연결 여부를 검증합니다.

### 6.6 Error Recording

`VideoService._save_analysis_error()`가 분석 단계(`metadata`, `scene_detection`, `visual_analysis`, `audio_analysis`, `intelligence_analysis`)에서 발생한 예외를 `analysis/{video_id}/errors.json`에 기록한 뒤 예외를 다시 발생시킵니다. 실패한 작업을 성공으로 처리하지 않습니다.

---

## 7. Runtime & Analysis Cache

### ResourceManager

`backend/app/core/runtime/resource_manager.py` — Semaphore로 작업 유형별 동시 실행 수를 제한합니다.

| Slot           | Responsibility                    | Setting               |
| -------------- | --------------------------------- | --------------------- |
| `media_slot()` | Metadata 및 Media Processing      | `MAX_MEDIA_WORKERS`   |
| `ai_slot()`    | Visual / Audio Analysis           | `MAX_AI_WORKERS`      |
| `llm_slot()`   | Intelligence Analysis 및 LLM 작업 | `MAX_LLM_CONCURRENCY` |

동기식 CPU / I/O 작업은 `asyncio.to_thread()`로 실행해 이벤트 루프 블로킹을 방지합니다. 이는 연산량 자체를 줄이지는 않으며, 실제 처리 시간 개선은 별도로 측정해야 합니다.

### AnalysisCache

`backend/app/core/runtime/analysis_cache.py` — 원본 영상 SHA-256 + 분석 단계 + 버전으로 Cache Key를 생성합니다.

| Analysis Stage        | Cache Key 구성                              |
| --------------------- | ------------------------------------------- |
| Metadata              | 원본 영상 해시                              |
| Scene Detection       | 원본 영상 해시 + Detection 설정             |
| Visual Analysis       | 원본 영상 해시 + Vision Model               |
| Audio Transcription   | 원본 영상 해시 + Model                      |
| Intelligence Analysis | 원본 영상 해시 + 모델 + 입력 분석 결과 해시 |

- JSON 기반 저장, 손상된 Cache 무시, 임시 파일 + `Path.replace()` Atomic Write
- Scene Detection Cache Hit 시 Keyframe / Manifest 존재 여부 검증, 없으면 무효화 후 재분석

---

## 8. Supervisor & LangGraph

### Execution Flow

`backend/app/core/graph/builder.py`

```mermaid
flowchart TD
    A[START] --> B[chat_input]
    B --> C[supervisor]
    C -->|next_agent| D[Agent Node]
    C -->|waiting / failed / completed| F[finalize]
    D --> E[evaluate]
    E -->|next_agent| D
    E -->|finish| F
    F --> G[chat_response]
    G --> H[END]
```

- `chat_input`: 최신 사용자 메시지를 `user_request`로 반영
- `supervisor`: `DecisionProvider`로 요청을 분석해 Execution Plan 생성
- `evaluate`: Agent 실행 후 `route_to_next_agent()`로 다음 Agent 결정 (Supervisor 재진입 시 Plan이 초기화되는 문제를 막기 위해 분리)
- `finalize`: 최종 `task_status` 갱신
- `chat_response`: `ChatProvider`로 실행 결과에 대한 응답 메시지 생성

### GraphState

`backend/app/core/state.py` — LangGraph 내부 상태(TypedDict)입니다.

| Field                                                                                | Description                  |
| ------------------------------------------------------------------------------------ | ---------------------------- |
| `messages`                                                                           | 대화 메시지 (`add_messages`) |
| `thread_id`, `task_id`, `user_id`, `project_id`                                      | 실행 식별자                  |
| `user_request`, `intent`, `requirements`                                             | 요청 및 분석 결과            |
| `source_video_ids`                                                                   | 원본 영상 ID 목록            |
| `execution_plan`                                                                     | Agent 실행 계획              |
| `current_agent`, `next_agent`                                                        | 현재 / 다음 Agent            |
| `analysis_results`, `editing_plan`, `timeline_id`, `generated_content`               | 결과 참조                    |
| `agent_results`, `input_refs`                                                        | Agent 실행 결과 및 입력 참조 |
| `completed_agents`, `failed_agents`                                                  | 완료 / 실패 Agent 목록       |
| `task_status`, `requires_approval`, `clarification_needed`, `clarification_question` | 진행 상태                    |
| `errors`                                                                             | 실행 중 발생한 오류          |

GraphState에는 대용량 데이터를 직접 넣지 않고 Storage / DB의 참조 ID만 전달합니다.

```python
TaskStatus = Literal["pending", "planning", "running", "waiting_for_input",
                     "waiting_for_approval", "completed", "failed"]
AgentStatus = Literal["pending", "running", "completed", "failed"]

class ExecutionStep(TypedDict):
    agent: AgentName
    action: str
    status: AgentStatus
    depends_on: list[AgentName]
    input_refs: list[str]
    output_refs: list[str]
```

### Decision Provider

`backend/app/core/decision/` — `DecisionProvider` 추상화와 `OllamaDecisionProvider`(ChatOllama + Structured Output, `temperature=0`)로 LLM 구현과 Supervisor를 분리합니다.

### Supervisor Decision Schema

`backend/app/core/schemas.py`

```python
Intent = Literal["analyze_video", "create_edit", "generate_content",
                 "publish", "full_workflow", "unknown"]
AgentName = Literal["video_analysis", "video_editing", "content", "publishing"]
```

| Model                  | 주요 필드                                                                                                         |
| ---------------------- | ----------------------------------------------------------------------------------------------------------------- |
| `ExecutionStepSchema`  | `agent`, `action`, `depends_on`                                                                                   |
| `SupervisorDecision`   | `intent`, `requirements`, `execution_plan`, `requires_approval`, `clarification_needed`, `clarification_question` |
| `AgentExecutionResult` | `agent`, `status`, `output_refs`, `error`, `error_type`, `started_at`, `completed_at`, `duration_ms`              |
| `ErrorResponse`        | `code`, `message`, `request_id`, `timestamp`                                                                      |

### Execution API & Checkpointer

- `GraphRunner` (`core/graph/runner.py`): `run()`, `get_state()`, `has_checkpoint()`, `resume()` (`Command(resume=...)`)
- `AsyncSqliteSaver`로 `thread_id` 단위 Checkpoint 저장
- `POST /executions`로 실행, `GET /executions/{thread_id}`로 상태 조회

### LangGraph Studio

`langgraph.json`에 두 개의 Graph가 등록되어 있습니다.

| Graph            | Entry                                      |
| ---------------- | ------------------------------------------ |
| `video_workflow` | `backend/app/core/graph/studio.py:graph`   |
| `chat`           | `backend/app/domains/chat/studio.py:graph` |

```bash
make studio
```

---

## 9. Agent Execution

### Agent Registry

`backend/app/core/agents/registry.py` — `create_agent_registry()`가 Agent 인스턴스를 LangGraph Node로 감싸 등록합니다.

Agent Node 동작:

1. Execution Plan에서 해당 Agent의 `pending` Step 조회
2. `depends_on` Agent의 완료된 `output_refs`를 `input_refs`로 전달
3. `execute_with_retry()`로 Agent 실행
4. `AgentExecutionResult`(실행 시간 포함)를 `agent_results`에 누적하고 Step 상태 갱신

### Retry Policy

`backend/app/core/agents/retry.py` — `RetryPolicy(max_attempts=3, initial_backoff_seconds=1.0, max_backoff_seconds=8.0)` 기반 지수 Backoff 재시도.

### Agents

| Agent                   | Implementation                                                                                                |
| ----------------------- | ------------------------------------------------------------------------------------------------------------- |
| `VideoAnalysisAgent`    | VideoService 분석 파이프라인 재사용, `analysis:{video_id}:{stage}` 참조 출력                                  |
| `VideoEditingAgent`     | `analysis:{video_id}:scenes` 입력 → `scene.json` 기반 Timeline 생성, `timeline:{id}` 출력 (`project_id` 필수) |
| `content`, `publishing` | `PlaceholderAgent`                                                                                            |

### Tool Layer

`backend/app/core/tools/` — Agent가 사용할 수 있는 Tool을 등록하고 권한을 제한합니다.

| Component                | Responsibility                             |
| ------------------------ | ------------------------------------------ |
| `BaseTool`               | `execute()` / `ainvoke()` → `ToolResult`   |
| `ToolRegistry`           | Tool 등록 / 조회                           |
| `ToolContext`            | Agent별 허용 Tool만 실행, 미허용 Tool 거부 |
| `AGENT_TOOL_PERMISSIONS` | Agent별 허용 Tool 목록                     |

등록된 Video Tool (`domains/video/tools/`):

| Tool                        | video_analysis | video_editing |
| --------------------------- | :------------: | :-----------: |
| `get_video_metadata`        |       ✅       |      ✅       |
| `get_video_scenes`          |       ✅       |      ✅       |
| `get_video_visual_analysis` |       ✅       |               |
| `get_video_audio_analysis`  |       ✅       |               |

---

## 10. AI Editing Planner

`backend/app/domains/video/editing/` (`schemas.py`, `strategies.py`, `planner.py`, `validator.py`)

통합 문맥과 Intelligence 결과로 구조화된 편집 명세를 생성합니다. **Editing Plan 생성은 실제 영상 파일을 자르거나 렌더링하는 작업과 구분됩니다.**

### Schema

| Model                | Responsibility                                                                                   |
| -------------------- | ------------------------------------------------------------------------------------------------ |
| `EditingInstruction` | `cut`, `caption`, `highlight`, `transition`, `audio`, `effect` 지시                              |
| `EditingSegment`     | 원본 구간(`source_start/end_seconds`), 순서, 선택 이유, Instruction                              |
| `EditingPlan`        | `video_id`, `editing_format`, `title`, `overall_strategy`, `target_duration_seconds`, `segments` |

### Strategy

| Format      | Target Duration | Strategy                         |
| ----------- | --------------: | -------------------------------- |
| `shorts`    |         15~60초 | Hook 및 주요 Highlight 우선      |
| `long_form` |      300~1200초 | 원본 Narrative 및 시간 순서 보존 |
| `highlight` |        30~180초 | 주요 이벤트 중심 구성            |

### Planner / Validator

- `EditingPlanner`: Strategy 선택 → Temporal Event 선택 → Scene과 시간 매칭 → Segment 생성(최대 길이 제한) → Highlight / Caption Instruction 생성 → 정렬
- `EditingPlanValidator`: 영상 ID 일치, 영상 길이 초과, 시간 유효성, Sequence 연속성, Instruction 범위, Target Duration 검증

### Production Pipeline

`backend/app/domains/video/pipeline/service.py`, `converters/editing_plan_to_timeline.py`

```mermaid
flowchart LR
    A[UnifiedVideoContext + Intelligence] --> B[EditingPlanner]
    B --> C[convert_editing_plan_to_timeline]
    C --> D[TimelineService.create_timeline]
```

`POST /videos/{video_id}/produce`로 실행하며 `EditingPlan`과 저장된 `Timeline`을 함께 반환합니다.

---

## 11. Timeline Domain

`backend/app/domains/timeline/`

원본 영상을 수정하지 않는 비파괴 편집 명세입니다. Timeline → Track → Clip 구조로 구성됩니다.

- Timeline CRUD 및 이름 변경
- Track 추가 / 삭제 / 순서 변경
- Clip 추가 / 삭제 / 이동(겹침 검증) / Trim / Split / 순서 변경 / Track 간 이동
- Scene Manifest(`scene.json`) 기반 Timeline 생성

| Repository                   | Description                        |
| ---------------------------- | ---------------------------------- |
| `TimelineRepository`         | Protocol                           |
| `InMemoryTimelineRepository` | 테스트용                           |
| `PostgresTimelineRepository` | 기본 사용 (`get_timeline_service`) |

DB 테이블: `timelines`, `timeline_tracks`, `timeline_clips`

---

## 12. Jobs & Background Processing

### Celery

`backend/app/infrastructure/queue/celery_app.py`

| Queue        | Routed Tasks                                    |
| ------------ | ----------------------------------------------- |
| `analysis`   | `app.domains.video.analysis.tasks.*`            |
| `rendering`  | `app.domains.video.rendering.tasks.*`           |
| `publishing` | `app.domains.video.publishing.tasks.*` (미구현) |
| `default`    | 그 외 (health ping, demo)                       |

- JSON 직렬화, `task_acks_late=True`, `worker_prefetch_multiplier=1`, `task_track_started=True`
- `JobTask` Base Class가 Task 시작 / 성공 / 실패 시 Job 상태를 자동 갱신

### Job Domain

`backend/app/domains/jobs/`

```python
JobType   = analysis | rendering | publishing
JobStatus = queued | running | succeeded | failed | cancelled
```

- `JobService`: 상태 전이 검증(`ALLOWED_TRANSITIONS`), Progress / Stage 갱신, 취소
- Repository: `PostgresJobRepository` (기본), `RedisJobRepository`
- Dispatcher: `dispatch_analysis_job()`, `dispatch_rendering_job()`, `dispatch_demo_job()` — 디스패치 실패 시 Job을 `failed`로 기록

---

## 13. Rendering

설계 문서: [`docs/ffmpeg-rendering-architecture.md`](docs/ffmpeg-rendering-architecture.md)

### Timeline Rendering (FFmpeg)

`backend/app/domains/video/rendering/`

1. `POST /rendering` → Timeline 조회 후 `dispatch_rendering_job()`으로 Celery `rendering` 큐에 전달
2. `render_video` Task가 `RenderingService.render()` 실행 및 Progress 보고
3. `FFmpegCommandBuilder`가 Timeline Clip 기반 FFmpeg 명령 구성
4. 렌더링 후 ffprobe로 출력 결과 검증

### FFmpeg Infrastructure

`backend/app/infrastructure/ffmpeg/`

- `commands.py`: `build_render_command()`, `build_timeline_render_command()`
- `runner.py`: `FFmpegRunner` (프로세스 실행, Timeout)
- `exceptions.py`: `FFmpegError` → `FFmpegNotFoundError`, `FFmpegExecutionError`, `FFmpegTimeoutError`

### Render Job Domain

`backend/app/domains/rendering/`

- `RenderStatus`: `pending` → `processing` → `completed` / `failed`
- 출력 옵션: `RenderFormat`(mp4 / mov / webm), `RenderResolution`, `RenderQuality`(low / medium / high)
- Repository: `PostgresRenderRepository` (기본, `render_jobs` 테이블), `InMemoryRenderRepository`
- 현재 `start` 엔드포인트는 상태 전환만 수행하며 FFmpeg 실행과는 아직 연결되지 않았습니다.

---

## 14. Database

- SQLAlchemy 2 Declarative (`infrastructure/database/base.py`)
- Engine / Session Factory (`infrastructure/database/session.py`, `DATABASE_URL`)
- 모든 ORM Model은 `infrastructure/database/models.py`에서 import되어 Alembic `target_metadata`에 등록

| Table             | Model                |
| ----------------- | -------------------- |
| `jobs`            | `JobModel`           |
| `timelines`       | `TimelineModel`      |
| `timeline_tracks` | `TimelineTrackModel` |
| `timeline_clips`  | `TimelineClipModel`  |
| `render_jobs`     | `RenderJobModel`     |

Migration:

```bash
uv run alembic revision --autogenerate -m "<message>"
uv run alembic upgrade head
```

> `alembic/versions/`에 아직 Migration 파일이 없습니다. 최초 실행 전 Migration 생성이 필요합니다.

---

## 15. Frontend

`frontend/apps/web` — React 19 + Vite + TypeScript, Feature-Sliced 구조.

```text
src/
├── app/        # providers, router, store
├── pages/      # dashboard, projects, workspace, settings
├── widgets/    # app-layout, header, sidebar, video-upload, video-analysis
├── entities/   # video, timeline, execution, content (api + hooks)
└── shared/     # api client, config(env), mock data/services
```

각 Entity API는 `VITE_USE_MOCK` 값에 따라 실제 Backend 또는 Mock Service를 사용합니다.

---

## 16. Training (Fine-tuning Dataset)

`training/` — Qwen2.5-7B-Instruct를 영상 이해(Video Understanding) 용도로 Fine-tuning하기 위한 데이터셋 도구입니다.

| File                          | Description        |
| ----------------------------- | ------------------ |
| `ANNOTATION_GUIDE.md`         | Annotation 기준    |
| `scripts/collect_dataset.py`  | 분석 결과 수집     |
| `scripts/validate_dataset.py` | 데이터 검증        |
| `scripts/prepare_dataset.py`  | 학습 포맷 변환     |
| `scripts/split_dataset.py`    | Train / Valid 분할 |
| `requirements.txt`            | `mlx-lm[train]`    |

---

## 17. Project Structure

```text
.
├── backend/
│   ├── run_graph.py                 # Graph 수동 실행 스크립트
│   └── app/
│       ├── main.py
│       ├── api/
│       │   ├── v1/                  # router.py, health.py
│       │   └── routes/queue.py
│       ├── core/
│       │   ├── config.py, state.py, schemas.py, supervisor.py
│       │   ├── lifespan.py, logging.py, exception_handlers.py
│       │   ├── agents/              # base, registry, retry, video_analysis, video_editing
│       │   ├── decision/            # base, ollama
│       │   ├── graph/               # builder, router, runner, runtime, dependencies, studio, nodes/
│       │   ├── middleware/          # request_id, request_logging, security
│       │   ├── runtime/             # resource_manager, analysis_cache
│       │   ├── security/            # file_validator, path_validator
│       │   └── tools/               # base, context, permissions, registry
│       ├── domains/
│       │   ├── chat/                # router, service, providers/, studio
│       │   ├── content/
│       │   ├── execution/
│       │   ├── jobs/                # service, dispatcher, models, postgres/redis repository
│       │   ├── rendering/           # Render Job (service, models, repositories/)
│       │   ├── timeline/            # service, models, repositories/
│       │   └── video/
│       │       ├── analysis/        # 비동기 분석 Task / Progress
│       │       ├── context/         # Context Fusion
│       │       ├── converters/      # EditingPlan → Timeline
│       │       ├── editing/         # Editing Planner
│       │       ├── pipeline/        # Production Pipeline
│       │       ├── rendering/       # FFmpeg 렌더링 Task / Builder
│       │       ├── tools/           # Agent Tools
│       │       ├── service.py, router.py, schemas.py
│       │       └── scene_detector.py, audio_*.py, visual_analyzer.py, intelligence_analyzer.py
│       └── infrastructure/
│           ├── database/
│           ├── ffmpeg/
│           ├── llm/
│           ├── queue/
│           └── vision/
├── frontend/apps/web/
├── training/
├── tests/
├── alembic/, alembic.ini
├── docs/ffmpeg-rendering-architecture.md
├── docker-compose.yml, Dockerfile
├── langgraph.json, Makefile
├── pyproject.toml, uv.lock
└── package.json, pnpm-workspace.yaml
```

---

## 18. Testing & CI

pytest + pytest-asyncio 기반이며, 실제 LLM을 호출하지 않고 Fake Decision Provider / Fake Agent / In-memory Repository를 주입해 검증합니다.

| Area                                                   | Path                           |
| ------------------------------------------------------ | ------------------------------ |
| Supervisor / Graph / Router / Registry / Retry / Cache | `tests/core/`                  |
| Graph Runner / Dependencies                            | `tests/core/graph/`            |
| Agents                                                 | `tests/core/agents/`           |
| Execution Service                                      | `tests/domains/execution/`     |
| Jobs (Service / Schema / Repository)                   | `tests/domains/jobs/`          |
| Timeline (Service / Router)                            | `tests/domains/timeline/`      |
| Context Fusion / Builder                               | `tests/domains/video/context/` |
| Editing Planner / Strategy / Validator / Caption       | `tests/domains/video/editing/` |
| Intelligence                                           | `tests/domains/video/`         |
| Video Tools                                            | `tests/domains/video/tools/`   |

```bash
make test                                    # 전체 (integration 제외)
uv run pytest tests/domains/video/editing/ -v
uv run pytest -m integration                 # 로컬 Ollama 등이 필요한 통합 테스트
```

`integration` 마커 테스트는 기본 실행에서 제외됩니다 (`pyproject.toml` `addopts`).

현재 기준: **169 passed, 3 deselected (integration)**, Ruff 통과.

### CI

`.github/workflows/ci.yml` — `main` Push 및 PR에서 실행

- **backend**: `uv sync --locked` → `ruff check backend tests` → `pytest -q`
- **frontend**: `pnpm install --frozen-lockfile` → `pnpm --filter ./frontend/apps/web build`

---

## 19. Architecture Principles

1. **Separate Decision and Execution** — LLM은 판단과 계획, 실제 영상 처리·렌더링은 Python Service와 FFmpeg가 담당
2. **Reference-Based State Management** — GraphState에는 참조 ID만 전달
3. **Provider Abstraction** — `DecisionProvider`, `ChatProvider`, `BaseLLMProvider`로 특정 LLM 종속 방지
4. **Repository Abstraction** — Protocol 기반 Repository로 Postgres / In-memory 교체 가능
5. **Reuse Existing Processing Components** — 분석 기능을 Agent / Tool 내부에 중복 구현하지 않음
6. **Non-destructive Editing** — 원본 보존, 편집 결과는 Timeline 명세로 관리
7. **Human-in-the-loop** — 필요 시 사용자 검토 및 승인 후 진행
8. **Resource-aware Execution** — 로컬 자원을 고려한 동시성 제어
9. **Asynchronous Heavy Work** — 분석·렌더링은 Celery Worker에서 API와 분리 실행
10. **Observable Execution** — Request ID, 단계별 상태, Job Progress, 오류 추적
11. **Evidence-based Intelligence** — 이벤트를 시간 정보와 Evidence Reference로 원본 데이터에 연결
12. **Least-privilege Tools** — Agent별 허용 Tool만 실행

---

## 20. Development Roadmap

### Phase 1. Core Architecture & Orchestration

- [x] GraphState / Supervisor Decision Schema / DecisionProvider
- [x] Supervisor, Evaluate Node, Agent Router, Graph Builder
- [x] Agent Registry, BaseAgent, Dependency Injection
- [x] `depends_on` 기반 output_refs → input_refs 전달
- [x] ResourceManager, AnalysisCache, 비동기 분석 파이프라인
- [x] Chat Input / Chat Response Node

### Phase 2. Agent Implementation

- [x] Video Analysis Agent
- [x] Video Editing Agent (Scene → Timeline)
- [x] Tool Layer 및 Agent별 Tool 권한
- [ ] Video Editing Agent ↔ Editing Planner 연결
- [ ] Content Agent
- [ ] Publishing Agent

### Phase 3. Execution Reliability

- [x] 분석 단계별 오류 기록
- [x] 실행 로그 및 Request ID 추적
- [x] LangGraph SQLite Checkpointer, Execution 조회 API
- [x] Agent Retry Policy
- [x] 공통 Exception Handler 및 Security Headers
- [ ] Timeout 처리 및 단계별 제한
- [ ] 사용자 승인 및 재개 API (`GraphRunner.resume` 연결)
- [ ] 실제 영상 기반 전체 Workflow 통합 테스트

### Phase 4. Multimodal Intelligence & Editing

- [x] UnifiedVideoContext, TemporalFusionEngine, UnifiedContextBuilder
- [x] Video Intelligence Analysis, Temporal Event 검증
- [x] Editing Plan Schema, Format별 Strategy, EditingPlanner, Validator
- [x] Editing Plan → Timeline 변환 (Production Pipeline)
- [ ] Hook / Event Selection 전략 고도화
- [ ] 여러 Scene에 걸친 Event 처리

### Phase 5. Timeline & Editing

- [x] Timeline / Track / Clip 비파괴 편집 명세
- [x] Timeline CRUD, Clip Move / Trim / Split / Reorder / Transfer
- [x] Scene Manifest 기반 Timeline 생성
- [x] PostgreSQL 영속화
- [ ] Audio / Video Synchronization

### Phase 6. Rendering & Export

- [x] FFmpeg Infrastructure (Command, Runner, Exceptions)
- [x] Timeline 기반 FFmpeg Command Builder
- [x] Celery 기반 Rendering / Analysis Job 및 Progress Tracking
- [x] Render Job 도메인 및 PostgreSQL 저장
- [ ] Render Job 도메인 ↔ FFmpeg 렌더링 Task 연결
- [ ] Export Presets (Shorts / Reels / TikTok)

### Phase 7. Frontend Editor

- [x] Vite + React 앱 골격, Routing, Layout
- [x] 영상 업로드 / 분석 결과 Widget (Mock 지원)
- [ ] AI 편집 요청 UI
- [ ] Timeline Editor
- [ ] Preview Player
- [ ] Rendering Progress / Export UI

### Phase 8. Publishing

- [ ] 플랫폼별 메타데이터 생성
- [ ] YouTube / Instagram / TikTok 연동
- [ ] 게시 상태 관리

### Infra

- [x] Docker Compose (API, Postgres, Redis, Analysis / Rendering Worker)
- [x] GitHub Actions CI
- [ ] Alembic 초기 Migration

---

## 21. Current Development Status

현재 프로젝트는 **분석 → Context Fusion → Intelligence → Editing Plan → Timeline까지 연결되어 있고, Celery 기반 비동기 분석·렌더링 Job, PostgreSQL 영속화, FFmpeg 렌더링 계층의 기본 구조를 갖춘 단계**입니다.

### Known Gaps

- Content / Publishing Agent는 Placeholder
- Video Editing Agent는 Scene 기반 Timeline만 생성 (Editing Planner 미연결)
- `domains/rendering`의 Render Job과 `domains/video/rendering`의 Celery 렌더링 Task가 분리되어 있음
- Alembic Migration 미생성
- Frontend는 Mock 중심이며 Timeline Editor 미구현
- 단위 테스트 통과가 실제 영상 Workflow의 정확도, 실행 시간, 렌더링 품질을 보장하지는 않음

### Next Priorities

1. Render Job 도메인과 FFmpeg 렌더링 Task 통합
2. Alembic 초기 Migration 작성
3. Video Editing Agent ↔ Editing Planner / Production Pipeline 연결
4. 사용자 승인 및 재개(resume) API
5. Hook / Event Selection 고도화
6. 실제 영상 기반 E2E 테스트 및 렌더링 품질 검증
7. Frontend Timeline Editor

**최종 목표는 사용자가 영상과 자연어 요청을 입력하면, AI가 원본 영상의 시각 및 오디오 정보를 통합 분석하고, 주요 이벤트를 식별한 뒤, 편집 계획과 Timeline을 구성하고, 최종 영상 렌더링 및 게시까지 수행하는 통합 영상 제작 환경을 만드는 것입니다.**
