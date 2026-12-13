import { test, expect } from "../fixtures/test";
import { createTestVideo } from "../helpers/video-fixture";
import { readFile, stat } from "node:fs/promises";
import { existsSync } from "node:fs";
import { resolve } from "node:path";
import { randomUUID } from "node:crypto";

const API_PREFIX = process.env.E2E_API_PREFIX ?? "/api/v1";

test.describe("Full Video Production Pipeline", () => {
  test.setTimeout(600_000);

  test("uploads, analyzes, produces and renders a video", async ({
    request,
  }) => {
    const video = createTestVideo();
    const projectId = randomUUID();

    try {
      // 1. Upload
      const uploadResponse = await request.post(`${API_PREFIX}/videos`, {
        multipart: {
          file: {
            name: "full-pipeline-sample.mp4",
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

      // 3. Analysis
      for (const stage of [
        "scenes",
        "visual-analysis",
        "audio-analysis",
        "intelligence",
      ]) {
        const response = await request.post(
          `${API_PREFIX}/videos/${videoId}/${stage}`,
        );

        expect(response.status(), `${stage}: ${await response.text()}`).toBe(
          200,
        );
      }

      // 4. Production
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

      expect(production.editing_plan).toBeDefined();
      expect(production.timeline).toBeDefined();

      const timelineId = production.timeline.id;

      expect(timelineId).toBeTruthy();

      // 5. Rendering
      const renderResponse = await request.post(`${API_PREFIX}/rendering`, {
        data: {
          timeline_id: timelineId,
          output_filename: `full-pipeline-${videoId}.mp4`,
          video_codec: "libx264",
          subtitle_mode: "none",
        },
      });

      expect([200, 202], await renderResponse.text()).toContain(
        renderResponse.status(),
      );

      const renderJob = await renderResponse.json();
      const jobId = renderJob.job_id ?? renderJob.id;

      expect(jobId).toBeTruthy();

      // 6. Poll rendering job
      let completedJob: Record<string, any> | undefined;

      await expect
        .poll(
          async () => {
            const response = await request.get(`${API_PREFIX}/jobs/${jobId}`);

            if (!response.ok()) {
              return `HTTP ${response.status()}`;
            }

            const job = await response.json();

            if (job.status === "failed") {
              throw new Error(`Rendering failed: ${JSON.stringify(job)}`);
            }

            if (job.status === "completed") {
              completedJob = job;
            }

            return job.status;
          },
          {
            timeout: 240_000,
            intervals: [2_000, 3_000, 5_000],
          },
        )
        .toBe("completed");

      // 7. Validate final output
      const result =
        completedJob?.result ?? completedJob?.output ?? completedJob;

      const outputPath = result?.output_path ?? result?.result?.output_path;

      expect(outputPath).toBeTruthy();
      expect(existsSync(outputPath)).toBe(true);

      const outputStats = await stat(resolve(outputPath));

      expect(outputStats.size).toBeGreaterThan(0);
      expect(outputPath).toMatch(/\.mp4$/);
    } finally {
      video.cleanup();
    }
  });
});
