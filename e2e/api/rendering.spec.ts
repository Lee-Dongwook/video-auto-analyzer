import { test, expect } from "../fixtures/test";
import { createTestVideo } from "../helpers/video-fixture";
import { readFile, stat } from "node:fs/promises";
import { existsSync } from "node:fs";
import { resolve } from "node:path";

const API_PREFIX = process.env.E2E_API_PREFIX ?? "/api/v1";
const JOB_POLL_INTERVAL = 2_000;
const JOB_TIMEOUT = 180_000;

test.describe("Video Rendering API", () => {
  test.setTimeout(420_000);

  test("renders a production timeline into an MP4 file", async ({
    request,
  }) => {
    const video = createTestVideo();

    try {
      // 1. Upload source video
      const uploadResponse = await request.post(`${API_PREFIX}/videos`, {
        multipart: {
          file: {
            name: "render-sample.mp4",
            mimeType: "video/mp4",
            buffer: await readFile(video.filePath),
          },
        },
      });

      expect(uploadResponse.status()).toBe(201);

      const { video_id: videoId } = await uploadResponse.json();

      // 2. Prepare video analysis
      const metadataResponse = await request.get(
        `${API_PREFIX}/videos/${videoId}/metadata`,
      );
      expect(metadataResponse.status()).toBe(200);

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

      // 3. Create production timeline
      const productionResponse = await request.post(
        `${API_PREFIX}/videos/${videoId}/produce`,
        {
          data: {
            project_id: crypto.randomUUID(),
            editing_format: "shorts",
          },
        },
      );

      expect(productionResponse.status(), await productionResponse.text()).toBe(
        200,
      );

      const production = await productionResponse.json();
      const timelineId = production.timeline?.id;

      expect(timelineId).toBeTruthy();

      // 4. Request FFmpeg rendering
      const renderResponse = await request.post(`${API_PREFIX}/rendering`, {
        data: {
          timeline_id: timelineId,
          output_filename: `e2e-${videoId}.mp4`,
          video_codec: "libx264",
          subtitle_mode: "none",
        },
      });

      expect(renderResponse.status(), await renderResponse.text()).toBe(200);

      const renderJob = await renderResponse.json();
      const jobId = renderJob.job_id ?? renderJob.id;

      expect(jobId).toBeTruthy();

      // 5. Wait for rendering job completion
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
              return job.status;
            }

            return job.status;
          },
          {
            timeout: JOB_TIMEOUT,
            intervals: [JOB_POLL_INTERVAL],
            message: "Waiting for FFmpeg rendering to complete",
          },
        )
        .toBe("completed");

      // 6. Validate rendering result
      expect(completedJob).toBeDefined();

      const result =
        completedJob?.result ?? completedJob?.output ?? completedJob;

      const outputPath = result.output_path ?? result.result?.output_path;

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
