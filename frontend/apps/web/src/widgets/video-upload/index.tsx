import { useState } from "react";
import { useNavigate } from "react-router-dom";

import { useUploadVideo } from "@/entities/video/hooks/use-video-mutations";

function VideoUpload() {
  const navigate = useNavigate();
  const uploadMutation = useUploadVideo();

  const [file, setFile] = useState<File | null>(null);
  const [validationError, setValidationError] = useState("");

  function handleFileChange(event: React.ChangeEvent<HTMLInputElement>) {
    const selectedFile = event.target.files?.[0];

    setValidationError("");
    setFile(null);

    if (!selectedFile) return;

    if (!selectedFile.type.startsWith("video/")) {
      setValidationError("Please select a valid video file.");
      return;
    }

    setFile(selectedFile);
  }

  async function handleUpload() {
    if (!file) return;

    try {
      const response = await uploadMutation.mutateAsync(file);

      navigate(`/workspace/${response.video_id}`);
    } catch {
      // Mutation error is displayed below.
    }
  }

  const errorMessage =
    validationError ||
    (uploadMutation.error instanceof Error ? uploadMutation.error.message : "");

  return (
    <section className="rounded-xl border border-zinc-800 bg-zinc-900/50 p-6">
      <div className="mb-5">
        <h3 className="text-lg font-semibold">Upload Video</h3>
        <p className="mt-1 text-sm text-zinc-400">
          Select a source video to start your AI editing workflow.
        </p>
      </div>

      <label
        htmlFor="video-upload"
        className="flex cursor-pointer flex-col items-center justify-center rounded-lg border border-dashed border-zinc-700 bg-zinc-950/50 px-6 py-10 transition-colors hover:border-zinc-500"
      >
        <span className="text-sm font-medium text-zinc-200">
          Choose a video file
        </span>

        <span className="mt-2 text-xs text-zinc-500">
          Supported formats depend on your browser and backend
        </span>

        <input
          id="video-upload"
          type="file"
          accept="video/*"
          className="sr-only"
          onChange={handleFileChange}
          disabled={uploadMutation.isPending}
        />
      </label>

      {file && (
        <div className="mt-4 rounded-lg border border-zinc-800 bg-zinc-950 p-4">
          <p className="truncate text-sm font-medium text-zinc-200">
            {file.name}
          </p>

          <p className="mt-1 text-xs text-zinc-500">
            {(file.size / (1024 * 1024)).toFixed(2)} MB
          </p>
        </div>
      )}

      {errorMessage && (
        <p className="mt-3 text-sm text-red-400">{errorMessage}</p>
      )}

      <button
        type="button"
        onClick={handleUpload}
        disabled={!file || uploadMutation.isPending}
        className="mt-5 w-full rounded-lg bg-white px-4 py-3 text-sm font-semibold text-zinc-950 transition-colors hover:bg-zinc-200 disabled:cursor-not-allowed disabled:bg-zinc-700 disabled:text-zinc-400"
      >
        {uploadMutation.isPending ? "Uploading..." : "Upload and Start"}
      </button>
    </section>
  );
}

export default VideoUpload;
