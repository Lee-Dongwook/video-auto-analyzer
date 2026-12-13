import { test, expect } from "../fixtures/test";
import { createTestVideo } from "../helpers/video-fixture";
import { readFile } from "node:fs/promises";

const API_PREFIX = process.env.E2E_API_PREFIX ?? "/api/v1";

test.describe("Video Analysis API", () => {
  test.setTimeout(180_000);

  test("analyzes an uploaded video through all analysis stages", async ({
    request,
  }) => {
    const video = createTestVideo();

    try {
      // 1. Upload
      const uploadResponse = await request.post(`${API_PREFIX}/videos`, {
        multipart: {
          file: {
            name: "analysis-sample.mp4",
            mimeType: "video/mp4",
            buffer: await readFile(video.filePath),
          },
        },
      });

      expect(uploadResponse.status()).toBe(201);

      const { video_id: videoId } = await uploadResponse.json();
      expect(videoId).toBeTruthy();

      // 2. Metadata
      const metadataResponse = await request.get(
        `${API_PREFIX}/videos/${videoId}/metadata`,
      );

      expect(metadataResponse.status()).toBe(200);

      const metadata = await metadataResponse.json();

      expect(metadata.video_id).toBe(videoId);
      expect(metadata.duration_seconds).toBeGreaterThan(0);

      // 3. Scene detection
      const scenesResponse = await request.post(
        `${API_PREFIX}/videos/${videoId}/scenes`,
      );

      expect(scenesResponse.status()).toBe(200);

      const scenes = await scenesResponse.json();

      expect(scenes.video_id).toBe(videoId);
      expect(scenes.scenes.length).toBeGreaterThan(0);

      // 4. Visual analysis
      const visualResponse = await request.post(
        `${API_PREFIX}/videos/${videoId}/visual-analysis`,
      );

      expect(visualResponse.status()).toBe(200);

      const visual = await visualResponse.json();

      expect(visual.video_id).toBe(videoId);

      // 5. Audio analysis
      const audioResponse = await request.post(
        `${API_PREFIX}/videos/${videoId}/audio-analysis`,
      );

      expect(audioResponse.status()).toBe(200);

      const audio = await audioResponse.json();

      expect(audio.video_id).toBe(videoId);

      // 6. Video intelligence
      const intelligenceResponse = await request.post(
        `${API_PREFIX}/videos/${videoId}/intelligence`,
      );

      expect(intelligenceResponse.status()).toBe(200);

      const intelligence = await intelligenceResponse.json();

      expect(intelligence.video_id).toBe(videoId);
      expect(intelligence.summary).toBeTruthy();
      expect(intelligence.temporal_events).toBeDefined();
    } finally {
      video.cleanup();
    }
  });
});
