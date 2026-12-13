import type { APIRequestContext } from "@playwright/test";

export class ApiClient {
  constructor(private readonly request: APIRequestContext) {}

  async get(path: string) {
    return this.request.get(path);
  }

  async post(path: string, data?: unknown) {
    return this.request.post(path, { data });
  }

  async upload(path: string, filePath: string) {
    return this.request.post(path, {
      multipart: {
        file: {
          name: filePath.split("/").pop() ?? "video.mp4",
          mimeType: "video/mp4",
          buffer: await import("node:fs/promises").then((fs) =>
            fs.readFile(filePath),
          ),
        },
      },
    });
  }
}
