# Video Understanding Dataset Annotation Guide

## 1. Purpose

This document defines annotation standards for the Video Understanding dataset.

The dataset is designed to fine-tune Qwen2.5-7B-Instruct to understand video content based on extracted metadata, visual analysis, and audio transcription.

The model should learn to:

- Understand the overall meaning of a video.
- Identify its main topic.
- Interpret temporal and narrative progression.
- Identify important events and their timestamps.
- Understand relationships between visual and audio information.
- Distinguish observed facts from uncertain interpretations.

The first training objective is video understanding, not video editing or content generation.

## 2. Annotation Workflow

Each dataset record consists of two major parts:

- `input`: Automatically extracted video analysis data.
- `annotation.target`: Human-written ground truth.

Recommended workflow:

1. Upload a real video.
2. Run metadata extraction.
3. Run scene detection.
4. Run visual analysis.
5. Run audio transcription.
6. Generate video context.
7. Review the extracted information.
8. Write human annotations.
9. Validate the completed record.
10. Include the record in dataset preparation.

Do not mark a record as completed until all required annotations have been reviewed.

## 3. Source Classification

Every record must have a source classification.

| Field               | Allowed value | Description                             |
| ------------------- | ------------- | --------------------------------------- |
| `source_type`       | `real`        | Analysis generated from a real video    |
| `source_type`       | `synthetic`   | Artificially created example            |
| `annotation.status` | `completed`   | Human annotation reviewed and completed |
| `annotation.status` | `synthetic`   | Synthetic example                       |

Only records satisfying both conditions are eligible for training:

- `source_type == "real"`
- `annotation.status == "completed"`

Synthetic records are reserved for pipeline testing and must not enter the training dataset by default.

## 4. Annotation Principles

### 4.1 Evidence-based annotation

Every annotation must be supported by the provided visual or audio evidence.

Do not invent:

- People’s identities.
- Exact locations.
- Product or brand names.
- Unobservable intentions.
- Events that are not supported by the input.

When information cannot be confirmed, explicitly state the uncertainty.

### 4.2 Separate facts and interpretations

Use the following distinction:

**Observed fact**

Information directly supported by visual or audio analysis.

Example:

- A person is holding a coffee cup.
- A cake is visible on the table.
- The speaker mentions visiting a new cafe.

**Interpretation**

A reasonable conclusion based on multiple observations.

Example:

- The video appears to be a cafe visit vlog.
- The scene emphasizes the cafe's atmosphere.

Interpretations should remain conservative and evidence-based.

### 4.3 Temporal accuracy

All timestamps must use seconds.

- `start_seconds`: Event or segment start time.
- `end_seconds`: Event or segment end time.

Requirements:

- Start time must be less than end time.
- Timestamps must remain within the video duration.
- Events should correspond to the relevant timeline sections.
- Do not invent precise timestamps when the evidence only supports an approximate range.

### 4.4 Uncertainty handling

If the input does not provide enough information, describe what cannot be confirmed.

Examples:

- The exact cafe name cannot be identified.
- The specific dessert type is unclear.
- The speaker's identity is unknown.

Do not omit uncertainty merely to make the annotation appear complete.

## 5. Target Schema

Every completed annotation must contain the following fields.

### 5.1 video_summary

A concise description of the entire video.

Requirements:

- Describe the main subject and activity.
- Include the overall progression when relevant.
- Avoid unnecessary details.
- Do not introduce unsupported information.

Recommended length: 1–3 sentences.

### 5.2 main_topic

The central subject of the video.

Requirements:

- Use a concise phrase.
- Focus on the primary topic rather than individual scenes.
- Avoid overly broad descriptions.

### 5.3 narrative_flow

Describes how the video progresses over time.

Each item must contain:

| Field           | Description                    |
| --------------- | ------------------------------ |
| `phase`         | Narrative stage                |
| `start_seconds` | Start timestamp                |
| `end_seconds`   | End timestamp                  |
| `description`   | What happens during this stage |

Suggested phases:

- `introduction`
- `development`
- `exploration`
- `highlight`
- `conclusion`

Use only phases that accurately describe the video.

### 5.4 key_events

Important events that contribute to the meaning or progression of the video.

Each event must contain:

| Field           | Description              |
| --------------- | ------------------------ |
| `start_seconds` | Event start timestamp    |
| `end_seconds`   | Event end timestamp      |
| `event`         | Description of the event |
| `importance`    | Relative importance      |
| `evidence`      | Supporting observations  |

Allowed importance values:

- `high`
- `medium`
- `low`

Evidence should identify the relevant visual or audio information.

Do not classify every scene as a key event.

### 5.5 overall_mood

Describes the overall emotional or atmospheric tone.

Examples:

- `friendly`
- `relaxed`
- `energetic`
- `serious`
- `dramatic`
- `informative`
- `cozy`

Use only labels supported by the input.

### 5.6 target_audience

Describes the likely audience based on the video's subject and presentation.

Examples:

- People interested in cafe visits.
- Viewers interested in cooking.
- People looking for travel information.

This field represents an inference, not a directly observed fact.

Avoid unsupported demographic assumptions such as exact age, gender, or income.

### 5.7 audio_visual_relationship

Explains how audio and visual information relate to each other.

Possible relationships:

- Audio directly describes the visible scene.
- Narration provides additional context.
- Background music establishes the mood.
- Audio and visual information are unrelated.
- Available evidence is insufficient to determine the relationship.

Do not assume synchronization merely because audio and visual information occur in the same scene.

### 5.8 uncertainties

Lists information that cannot be confirmed from the available input.

Examples:

- Exact location is unknown.
- The identity of a person is unknown.
- The specific product model cannot be identified.

Use an empty list only when no meaningful uncertainty remains.

## 6. Quality Checklist

Before changing `annotation.status` to `completed`, verify the following.

### Input quality

- [ ] Metadata is present and valid.
- [ ] Timeline is ordered by timestamp.
- [ ] Visual descriptions are meaningful.
- [ ] Audio transcription is reviewed.
- [ ] Transcript timestamps are valid.

### Annotation quality

- [ ] Summary represents the entire video.
- [ ] Main topic is specific and accurate.
- [ ] Narrative flow follows the actual timeline.
- [ ] Key events are genuinely important.
- [ ] Every key event has supporting evidence.
- [ ] Mood labels are evidence-based.
- [ ] Audience descriptions avoid unsupported assumptions.
- [ ] Audio-visual relationships are accurately described.
- [ ] Uncertainties are explicitly recorded.

### Dataset quality

- [ ] Source video is real.
- [ ] Source video ID is unique.
- [ ] No unsupported information was introduced.
- [ ] Annotation has been reviewed.
- [ ] Validation script passes.

## 7. Annotation Status

Use the following lifecycle:

| Status        | Meaning                                        |
| ------------- | ---------------------------------------------- |
| `pending`     | Annotation has not started                     |
| `in_progress` | Annotation is being written                    |
| `review`      | Annotation is awaiting review                  |
| `completed`   | Annotation is approved for dataset preparation |
| `rejected`    | Record is unsuitable for training              |

Note: The current dataset preparation script accepts only `completed` real records. If additional lifecycle statuses are adopted, update the validation script's allowed status policy accordingly.

## 8. Dataset Philosophy

The goal is not to maximize the number of annotations at the expense of quality.

A smaller dataset with accurate, consistent, evidence-based annotations is preferable to a larger dataset containing speculative or contradictory labels.

Prioritize:

1. Annotation correctness.
2. Temporal accuracy.
3. Evidence traceability.
4. Consistent labeling.
5. Dataset diversity.

The model should learn to understand what the video actually contains, not what an annotator assumes it contains.
