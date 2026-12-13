import { execFileSync } from "node:child_process";
import { mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

export function createTestVideo(): {
  filePath: string;
  cleanup: () => void;
} {
  const directory = mkdtempSync(join(tmpdir(), "ai-video-e2e-"));
  const filePath = join(directory, "sample.mp4");

  execFileSync("ffmpeg", [
    "-y",
    "-f",
    "lavfi",
    "-i",
    "color=c=black:s=320x240:d=1:r=24",
    "-an",
    "-c:v",
    "libx264",
    "-pix_fmt",
    "yuv420p",
    "-movflags",
    "+faststart",
    filePath,
  ]);

  return {
    filePath,
    cleanup: () => rmSync(directory, { recursive: true, force: true }),
  };
}
