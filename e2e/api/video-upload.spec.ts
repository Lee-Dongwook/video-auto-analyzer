import { test, expect } from "../fixtures/test";
import { createTestVideo } from "../helpers/video-fixture";

const API_PREFIX = process.env.E2E_API_PREFIX ?? "/api/v1";

test.describe("Video Upload API", () => {
  test("uploads a video and retrieves its metadata", async ({ request }) => {
    const video = createTestVideo();

    try {
      // 1. Upload video
      const uploadResponse = await request.post(`${API_PREFIX}/videos`, {
        multipart: {
          file: {
            name: "sample.mp4",
            mimeType: "video/mp4",
            buffer: await import("node:fs/promises").then((fs) =>
              fs.readFile(video.filePath),
            ),
          },
        },
      });

      expect(uploadResponse.status()).toBe(201);

      const uploadData = await uploadResponse.json();

      expect(uploadData).toMatchObject({
        filename: "sample.mp4",
        content_type: "video/mp4",
        status: "uploaded",
      });

      expect(uploadData.video_id).toBeTruthy();
      expect(uploadData.size).toBeGreaterThan(0);

      // 2. Retrieve metadata
      const metadataResponse = await request.get(
        `${API_PREFIX}/videos/${uploadData.video_id}/metadata`,
      );

      console.log("Upload status:", uploadResponse.status());
      console.log("Upload response:", await uploadResponse.text());

      expect(metadataResponse.status()).toBe(200);

      const metadata = await metadataResponse.json();

      expect(metadata.video_id).toBe(uploadData.video_id);
    } finally {
      video.cleanup();
    }
  });
});
