# FFmpeg Rendering Architecture v1

## 1. Overview

### Purpose

AI Video Production Platform의 영상 렌더링 아키텍처를 정의한다.

본 시스템은 영상 분석 결과를 기반으로 AI가 편집 계획을 생성하고, 해당 계획을 실행 가능한 렌더링 명세로 변환한 뒤 FFmpeg를 통해 최종 영상 파일을 생성하는 것을 목표로 한다.

렌더링 시스템은 단순한 FFmpeg 명령 실행기가 아니라 다음 역할을 수행하는 독립적인 실행 계층으로 설계한다.

- 편집 계획을 렌더링 명세로 변환
- 렌더링 작업 생성 및 상태 관리
- FFmpeg 실행 및 프로세스 제어
- 영상, 음성, 자막 필터 구성
- 렌더링 결과 검증
- 결과 파일 및 실행 메타데이터 관리

### Design Principles

1. **Domain Separation**: Editing, Timeline, Rendering의 책임을 분리한다.
2. **Engine Abstraction**: FFmpeg 구현을 상위 서비스에서 분리한다.
3. **Asynchronous Execution**: 렌더링 작업은 API 요청과 독립적으로 실행한다.
4. **Reproducibility**: 동일한 렌더링 명세와 입력 파일로 재현 가능한 결과를 생성한다.
5. **Validation**: FFmpeg 실행 성공과 최종 결과물의 정상 생성을 별도로 검증한다.
6. **Traceability**: 렌더링 결과와 원본 영상의 시간 정보 및 편집 근거를 추적할 수 있도록 한다.

---

## 2. Domain Architecture

### 2.1 Existing Domains

현재 구현된 도메인은 다음과 같다.

| Domain       | Responsibility                                     |
| ------------ | -------------------------------------------------- |
| Context      | 영상 분석 데이터의 통합 및 시간 기반 정렬          |
| Intelligence | 영상 내 주요 이벤트 및 의미 분석                   |
| Editing      | 영상 포맷에 따른 편집 의사결정 및 EditingPlan 생성 |
| Timeline     | Track, Clip, Scene Manifest 기반 타임라인 구성     |

### 2.2 Rendering Domain

Rendering Domain은 Timeline을 실제 영상 파일로 변환하는 실행 계층이다.

```text
Video Domain
│
├── context/
│   └── UnifiedVideoContext
│
├── intelligence/
│   └── VideoIntelligence
│
├── editing/
│   └── EditingPlan
│
├── timeline/
│   └── Timeline
│
└── rendering/
    ├── schemas.py
    ├── builder.py
    ├── service.py
    ├── manager.py
    │
    ├── engine/
    │   ├── base.py
    │   └── ffmpeg.py
    │
    ├── filters/
    │   ├── video.py
    │   ├── audio.py
    │   └── subtitle.py
    │
    └── validators/
        └── output.py
```

각 모듈의 책임은 다음과 같다.

| Module               | Responsibility                                    |
| -------------------- | ------------------------------------------------- |
| schemas.py           | RenderSpecification, RenderJob, RenderResult 정의 |
| builder.py           | Timeline을 RenderSpecification으로 변환           |
| service.py           | 렌더링 유스케이스 오케스트레이션                  |
| manager.py           | Job 생성, 상태, 취소, 진행률 관리                 |
| engine/base.py       | 렌더링 엔진 인터페이스                            |
| engine/ffmpeg.py     | FFmpeg 명령 구성 및 프로세스 실행                 |
| filters/video.py     | 영상 필터 구성                                    |
| filters/audio.py     | 음성 필터 구성                                    |
| filters/subtitle.py  | 자막 필터 구성                                    |
| validators/output.py | 렌더링 결과 검증                                  |

각 모듈은 초기 구현 범위에 따라 단계적으로 추가한다.

---

## 3. End-to-End Data Flow

```text
Source Video
     │
     ▼
Video Analysis
     │
     ▼
UnifiedVideoContext
     │
     ▼
Video Intelligence
     │
     ▼
EditingPlanner
     │
     ▼
EditingPlan
     │
     ▼
Timeline Builder
     │
     ▼
Timeline Domain
     │
     ▼
RenderSpecBuilder
     │
     ▼
RenderSpecification
     │
     ▼
RenderJobManager
     │
     ▼
FFmpeg Rendering Engine
     │
     ├── Video Processing
     ├── Audio Processing
     ├── Subtitle Rendering
     │
     ▼
Output Composition
     │
     ▼
Output Validation
     │
     ▼
Final Video
```

### Domain Boundaries

- Editing Domain은 무엇을 어떻게 편집할지 결정한다.
- Timeline Domain은 편집 결과를 시간 기반 구조로 표현한다.
- Rendering Domain은 타임라인을 실행 가능한 작업으로 변환하고 결과물을 생성한다.
- FFmpeg Engine은 실제 미디어 처리를 담당한다.

Rendering Domain은 EditingPlanner의 내부 의사결정 로직에 직접 의존하지 않는다.

---

## 4. Render Specification

### 4.1 Purpose

RenderSpecification은 Timeline과 실제 렌더링 엔진 사이의 데이터 계약이다.

특정 엔진의 명령어나 필터 문법을 포함하지 않고, 렌더링에 필요한 입력 및 출력 설정을 표현한다.

### 4.2 Proposed Structure

```text
RenderSpecification
├── source
│   └── input_path
│
├── output
│   ├── output_path
│   ├── container
│   ├── video_codec
│   ├── audio_codec
│   ├── resolution
│   ├── frame_rate
│   └── bitrate
│
├── segments[]
│   ├── source_start
│   ├── source_end
│   ├── output_start
│   ├── output_end
│   ├── video_settings
│   ├── audio_settings
│   └── captions[]
│
└── metadata
    ├── video_id
    ├── timeline_id
    └── created_at
```

실제 Pydantic 모델과 필드 제약 조건은 구현 단계에서 확정한다.

### 4.3 Timestamp Policy

렌더링에서는 원본 시간과 출력 시간을 분리한다.

예시:

| Segment   | Source Timestamp | Output Timestamp |
| --------- | ---------------- | ---------------- |
| Segment 1 | 30s–40s          | 0s–10s           |
| Segment 2 | 55s–65s          | 10s–20s          |
| Segment 3 | 90s–100s         | 20s–30s          |

- Source Timestamp: 원본 영상에서 가져올 구간
- Output Timestamp: 최종 영상에서 배치될 구간

원본 시간 정보는 추적 가능성을 위해 유지한다.
자막과 렌더링 효과는 출력 타임라인을 기준으로 적용한다.

---

## 5. Render Job Lifecycle

렌더링은 시간이 오래 걸릴 수 있으므로 API 요청과 실제 렌더링 실행을 분리한다.

### 5.1 Job Lifecycle

```text
PENDING
   │
   ▼
PROCESSING
   │
   ├── COMPLETED
   │
   ├── FAILED
   │
   └── CANCELLED
```

### 5.2 Job Responsibilities

RenderJobManager는 다음 기능을 담당한다.

- 렌더링 Job 생성
- Job 상태 관리
- 렌더링 진행률 관리
- 실행 중인 작업 취소
- 오류 및 실패 원인 기록
- 렌더링 결과 연결

### 5.3 API Proposal

| Method | Endpoint                    | Responsibility   |
| ------ | --------------------------- | ---------------- |
| POST   | `/videos/{video_id}/render` | 렌더링 작업 생성 |
| GET    | `/renders/{job_id}`         | 렌더링 상태 조회 |
| POST   | `/renders/{job_id}/cancel`  | 렌더링 취소      |
| GET    | `/renders/{job_id}/result`  | 렌더링 결과 조회 |

API는 제안 사항이며 기존 API 구조와 통합할 때 확정한다.

---

## 6. FFmpeg Execution Pipeline

### 6.1 Pipeline Stages

**Stage 1. Input Validation**

- 원본 영상 파일 존재 여부
- 입력 파일 접근 권한
- FFprobe 기반 입력 메타데이터 조회
- Source Timestamp 범위 검증

**Stage 2. Video Processing**

- 영상 구간 추출
- Segment 순서 구성
- 해상도 및 종횡비 조정
- 필요한 영상 필터 적용

**Stage 3. Audio Processing**

- 오디오 구간 추출
- 볼륨 조정
- Fade In / Fade Out
- 음소거 및 오디오 스트림 처리

**Stage 4. Subtitle Rendering**

- 자막 시간 매핑
- 자막 위치 및 스타일 적용
- 자막 파일 또는 필터 기반 합성

**Stage 5. Composition**

- 영상 및 오디오 결합
- Segment 연결
- 최종 타임라인 구성

**Stage 6. Encoding**

- 비디오 코덱 설정
- 오디오 코덱 설정
- 컨테이너 설정
- 출력 파일 생성

**Stage 7. Output Validation**

- 출력 파일 존재 여부
- 파일 크기 검증
- 영상 길이 검증
- 해상도 검증
- 비디오 및 오디오 스트림 검증

### 6.2 Initial Rendering Strategy

초기 버전에서는 다음 기능을 우선 지원한다.

1. 단일 원본 영상 기반 구간 추출
2. 여러 Segment 연결
3. 자막 합성
4. 기본 오디오 처리
5. MP4 출력

초기에는 복잡한 트랜지션, 다중 영상 소스, 고급 이펙트, GPU 가속을 필수 범위에 포함하지 않는다.

---

## 7. Process Management

FFmpeg는 외부 프로세스로 실행한다.

실행 계층은 다음 책임을 갖는다.

- FFmpeg 프로세스 시작
- 표준 출력 및 표준 오류 수집
- 진행률 파싱
- 프로세스 종료 코드 확인
- 취소 요청 시 프로세스 종료
- 실패 시 오류 정보 전달

FFmpeg 진행률은 `-progress` 옵션을 활용하는 방식을 우선 검토한다.

실행 명령은 문자열 하나로 구성해 셸에 전달하기보다 인자 배열로 구성해 실행한다.

또한 사용자 입력을 FFmpeg 명령어에 직접 삽입하지 않고, 명세 검증 및 인자 구성을 거치도록 한다.

---

## 8. Output Validation

FFmpeg 프로세스의 종료 코드만으로 결과물의 정상 여부를 판단하지 않는다.

OutputValidator는 FFprobe를 활용해 실제 생성된 파일을 검증한다.

초기 검증 항목:

| Validation   | Description                               |
| ------------ | ----------------------------------------- |
| File Exists  | 출력 파일 존재 여부                       |
| File Size    | 비어 있지 않은 파일인지 확인              |
| Duration     | 예상 출력 길이와 비교                     |
| Resolution   | 지정된 해상도와 일치하는지 확인           |
| Video Stream | 비디오 스트림 존재 여부                   |
| Audio Stream | 오디오 스트림 존재 여부 및 요구 조건 확인 |

검증에 실패하면 해당 RenderJob은 FAILED 상태로 처리하고 원인을 기록한다.

---

## 9. Error Handling

예상 오류는 다음과 같이 분류한다.

| Error Category      | Example                       |
| ------------------- | ----------------------------- |
| INPUT_ERROR         | 원본 파일 누락 또는 접근 실패 |
| SPECIFICATION_ERROR | 잘못된 렌더링 명세            |
| PROCESS_ERROR       | FFmpeg 실행 실패              |
| ENCODING_ERROR      | 인코딩 실패                   |
| VALIDATION_ERROR    | 출력 파일 검증 실패           |
| RESOURCE_ERROR      | 디스크 공간 또는 리소스 부족  |
| CANCELLED           | 사용자 요청에 의한 작업 취소  |

실패 정보에는 오류 유형, 메시지, 실행 단계, 관련 Job ID를 포함한다.

---

## 10. Storage Strategy

초기에는 기존 영상 저장 구조와 분리된 렌더링 결과 디렉터리를 사용한다.

```text
storage/
├── uploads/
│   └── {video_id}/
│       └── source.mp4
│
├── analysis/
│   └── {video_id}/
│
└── renders/
    └── {job_id}/
        ├── output.mp4
        ├── render.log
        └── metadata.json
```

- `output.mp4`: 최종 렌더링 결과
- `render.log`: FFmpeg 실행 및 오류 로그
- `metadata.json`: 렌더링 설정과 결과 메타데이터

임시 파일의 저장 위치와 삭제 정책은 실제 실행 전략을 확정할 때 결정한다.

---

## 11. Implementation Roadmap

| Phase   | Scope                                   | Status      |
| ------- | --------------------------------------- | ----------- |
| Phase 1 | Rendering Architecture 설계             | In Progress |
| Phase 2 | Render Specification Schema             | Planned     |
| Phase 3 | Timeline → Render Specification Builder | Planned     |
| Phase 4 | FFmpeg Engine 기본 구현                 | Planned     |
| Phase 5 | Segment Trimming 및 Composition         | Planned     |
| Phase 6 | Subtitle / Audio Processing             | Planned     |
| Phase 7 | Render Job Lifecycle                    | Planned     |
| Phase 8 | Output Validation                       | Planned     |
| Phase 9 | End-to-End Rendering Integration        | Planned     |

---

## 12. Out of Scope for v1

다음 기능은 초기 렌더링 파이프라인의 안정화 이후 검토한다.

- GPU 기반 하드웨어 인코딩 최적화
- 다중 원본 영상 편집
- 복잡한 트랜지션 및 모션 그래픽
- 실시간 프리뷰 렌더링
- 분산 렌더링 Worker
- 클라우드 스토리지 및 CDN 연동
- 렌더링 작업 재시도 및 부분 복구
- 고급 색 보정 및 오디오 믹싱

---

## 13. Architecture Decisions to Confirm

구현에 들어가기 전에 다음 사항을 확정해야 한다.

1. Timeline Domain을 Rendering Domain의 유일한 입력 계약으로 사용할 것인가?
2. 초기 영상 합성은 Segment별 임시 파일 생성 후 Concatenation하는 방식으로 진행할 것인가, 단일 Filter Complex를 사용할 것인가?
3. 렌더링 작업은 초기에는 FastAPI Background Task로 실행할 것인가, 별도의 Worker 프로세스로 분리할 것인가?
4. 자막은 FFmpeg `subtitles` 필터를 이용한 Burn-in 방식으로 시작할 것인가?
5. 렌더링 결과 및 임시 파일의 보존 기간과 정리 정책은 어떻게 할 것인가?

위 항목은 v1 구현 범위를 결정하는 핵심 아키텍처 결정 사항이다.
