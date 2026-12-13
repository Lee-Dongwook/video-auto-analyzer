import { test, expect } from "../fixtures/test";
import { createTestVideo } from "../helpers/video-fixture";
import { readFile } from "node:fs/promises";
import { randomUUID } from "node:crypto";

const API_PREFIX = process.env.E2E_API_PREFIX ?? "/api/v1";

test.describe("Video Production API", () => {
  test.setTimeout(300_000);

  test("creates an editing plan and timeline from an analyzed video", async ({
    request,
  }) => {
    const video = createTestVideo();

    try {
      // 1. Upload video
      const uploadResponse = await request.post(`${API_PREFIX}/videos`, {
        multipart: {
          file: {
            name: "production-sample.mp4",
            mimeType: "video/mp4",
            buffer: await readFile(video.filePath),
          },
        },
      });

      expect(uploadResponse.status()).toBe(201);

      const { video_id: videoId } = await uploadResponse.json();
      expect(videoId).toBeTruthy();

      // 2. Prepare analysis data
      const analysisEndpoints = [
        `/videos/${videoId}/metadata`,
        `/videos/${videoId}/scenes`,
        `/videos/${videoId}/visual-analysis`,
        `/videos/${videoId}/audio-analysis`,
        `/videos/${videoId}/intelligence`,
      ];

      for (const endpoint of analysisEndpoints) {
        const method = endpoint.endsWith("/metadata") ? "GET" : "POST";

        const response =
          method === "GET"
            ? await request.get(`${API_PREFIX}${endpoint}`)
            : await request.post(`${API_PREFIX}${endpoint}`);

        expect(
          response.status(),
          `${method} ${endpoint}: ${await response.text()}`,
        ).toBe(200);
      }

      // 3. Create production
      const projectId = randomUUID();

      const productionResponse = await request.post(
        `${API_PREFIX}/videos/${videoId}/produce`,
        {
          data: {
            project_id: projectId,
            editing_format: "shorts",
          },
        },
      );

      expect(productionResponse.status(), await productionResponse.text()).toBe(
        200,
      );

      const production = await productionResponse.json();

      // 4. Validate editing plan
      expect(production.editing_plan).toBeDefined();
      expect(production.editing_plan.segments).toBeDefined();
      expect(Array.isArray(production.editing_plan.segments)).toBe(true);

      // 5. Validate timeline
      expect(production.timeline).toBeDefined();
      expect(production.timeline.id).toBeTruthy();
      expect(production.timeline.tracks).toBeDefined();
      expect(Array.isArray(production.timeline.tracks)).toBe(true);
    } finally {
      video.cleanup();
    }
  });
});
