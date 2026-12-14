import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useTranslation } from "react-i18next";

import { useUploadVideo } from "@/entities/video/hooks/use-video-mutations";

function VideoUpload() {
  const navigate = useNavigate();
  const { t } = useTranslation();
  const uploadMutation = useUploadVideo();

  const [file, setFile] = useState<File | null>(null);
  const [validationError, setValidationError] = useState("");

  function handleFileChange(event: React.ChangeEvent<HTMLInputElement>) {
    const selectedFile = event.target.files?.[0];

    setValidationError("");
    setFile(null);
    uploadMutation.reset();

    if (!selectedFile) return;

    if (!selectedFile.type.startsWith("video/")) {
      setValidationError(t("videoUpload.invalidFile"));
      return;
    }

    setFile(selectedFile);
  }

  async function handleUpload() {
    if (!file || uploadMutation.isPending) return;

    try {
      const response = await uploadMutation.mutateAsync(file);

      navigate(`/app/workspace/${response.video_id}`);
    } catch {
      // Mutation error is displayed below.
    }
  }

  const errorMessage =
    validationError ||
    (uploadMutation.error instanceof Error ? uploadMutation.error.message : "");

  return (
    <section className="w-full">
      <div className="mb-6">
        <h3 className="text-xl font-semibold tracking-tight text-slate-900">
          {t("videoUpload.title")}
        </h3>

        <p className="mt-2 text-sm leading-6 text-slate-500">
          {t("videoUpload.description")}
        </p>
      </div>

      {/* Upload Area */}
      <label
        htmlFor="video-upload"
        className={[
          "group flex min-h-55 cursor-pointer flex-col items-center justify-center",
          "rounded-xl border-2 border-dashed px-6 py-10 text-center",
          "transition-all duration-200",
          file
            ? "border-indigo-300 bg-indigo-50/40"
            : "border-slate-200 bg-slate-50/70 hover:border-indigo-300 hover:bg-indigo-50/30",
          uploadMutation.isPending ? "pointer-events-none opacity-60" : "",
        ].join(" ")}
      >
        <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-white text-indigo-600 shadow-sm ring-1 ring-slate-200 transition group-hover:scale-105 group-hover:ring-indigo-200">
          <svg
            viewBox="0 0 24 24"
            fill="none"
            className="h-7 w-7"
            stroke="currentColor"
            strokeWidth="1.7"
          >
            <path
              d="M12 16V4m0 0L7 9m5-5 5 5"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
            <path
              d="M4 16.5v2A1.5 1.5 0 0 0 5.5 20h13a1.5 1.5 0 0 0 1.5-1.5v-2"
              strokeLinecap="round"
            />
          </svg>
        </div>

        <p className="mt-5 text-sm font-semibold text-slate-800">
          {file ? t("videoUpload.changeFile") : t("videoUpload.chooseFile")}
        </p>

        <p className="mt-2 text-xs text-slate-400">
          {t("videoUpload.supportedFormats")}
        </p>

        <input
          id="video-upload"
          type="file"
          accept="video/*"
          className="sr-only"
          onChange={handleFileChange}
          disabled={uploadMutation.isPending}
        />
      </label>

      {/* Selected File */}
      {file && (
        <div className="mt-4 flex items-center gap-4 rounded-xl border border-slate-200 bg-white p-4">
          <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-lg bg-indigo-50 text-indigo-600">
            <svg
              viewBox="0 0 24 24"
              fill="none"
              className="h-5 w-5"
              stroke="currentColor"
              strokeWidth="1.7"
            >
              <rect x="3" y="5" width="18" height="14" rx="2" />
              <path d="m10 9 5 3-5 3z" strokeLinejoin="round" />
            </svg>
          </div>

          <div className="min-w-0 flex-1">
            <p className="truncate text-sm font-semibold text-slate-800">
              {file.name}
            </p>

            <p className="mt-1 text-xs text-slate-400">
              {(file.size / (1024 * 1024)).toFixed(2)} MB
            </p>
          </div>

          <span className="shrink-0 rounded-full bg-green-50 px-2.5 py-1 text-xs font-medium text-green-700">
            {t("videoUpload.ready")}
          </span>
        </div>
      )}

      {/* Error */}
      {errorMessage && (
        <div
          role="alert"
          className="mt-4 rounded-lg border border-red-100 bg-red-50 px-4 py-3 text-sm text-red-600"
        >
          {errorMessage}
        </div>
      )}

      {/* Upload Button */}
      <button
        type="button"
        onClick={handleUpload}
        disabled={!file || uploadMutation.isPending}
        className="mt-5 flex w-full items-center justify-center gap-2 rounded-xl bg-indigo-600 px-5 py-3.5 text-sm font-semibold text-white shadow-sm shadow-indigo-600/10 transition hover:bg-indigo-700 disabled:cursor-not-allowed disabled:bg-slate-200 disabled:text-slate-400 disabled:shadow-none"
      >
        {uploadMutation.isPending && (
          <svg className="h-4 w-4 animate-spin" viewBox="0 0 24 24" fill="none">
            <circle
              className="opacity-25"
              cx="12"
              cy="12"
              r="10"
              stroke="currentColor"
              strokeWidth="4"
            />
            <path
              className="opacity-75"
              fill="currentColor"
              d="M4 12a8 8 0 0 1 8-8V0C5.373 0 0 5.373 0 12h4z"
            />
          </svg>
        )}

        {uploadMutation.isPending
          ? t("videoUpload.uploading")
          : t("videoUpload.uploadAndStart")}
      </button>
    </section>
  );
}

export default VideoUpload;
