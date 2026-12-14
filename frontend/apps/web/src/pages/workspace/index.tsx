import { useParams } from "react-router-dom";

import { useVideoMetadata } from "@/entities/video/hooks/use-video-queries";
import VideoAnalysis from "@/widgets/video-analysis";

function WorkspacePage() {
  const { videoId } = useParams();

  const metadataQuery = useVideoMetadata(videoId ?? null);

  if (!videoId) {
    return <p className="text-sm text-red-600">Video ID is missing.</p>;
  }

  if (metadataQuery.isPending) {
    return (
      <div className="mx-auto max-w-7xl py-10">
        <p className="text-sm text-muted-foreground">
          Loading video metadata...
        </p>
      </div>
    );
  }

  if (metadataQuery.isError) {
    return (
      <div className="mx-auto max-w-7xl py-10">
        <p role="alert" className="text-sm text-red-600">
          Failed to load video metadata: {metadataQuery.error.message}
        </p>

        <button
          type="button"
          onClick={() => metadataQuery.refetch()}
          className="mt-3 rounded-lg bg-indigo-600 px-4 py-2 text-sm text-white"
        >
          Retry
        </button>
      </div>
    );
  }

  const metadata = metadataQuery.data;

  return (
    <div className="mx-auto max-w-7xl space-y-6">
      <section>
        <h2 className="text-2xl font-bold tracking-tight text-foreground">
          Video Workspace
        </h2>

        <p className="mt-2 break-all font-mono text-xs text-muted-foreground">
          Video ID: {videoId}
        </p>
      </section>

      <section className="rounded-xl border border-border bg-card p-5">
        <h3 className="text-lg font-semibold text-foreground">
          Video Metadata
        </h3>

        <pre className="mt-4 overflow-x-auto rounded-lg bg-muted p-4 text-xs">
          {JSON.stringify(metadata, null, 2)}
        </pre>
      </section>

      <VideoAnalysis videoId={videoId} />
    </div>
  );
}

export default WorkspacePage;
