import { useParams } from "react-router-dom";

import VideoAnalysis from "@/widgets/video-analysis";

function WorkspacePage() {
  const { videoId } = useParams();

  if (!videoId) {
    return <p className="text-sm text-red-600">Video ID is missing.</p>;
  }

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

      <VideoAnalysis videoId={videoId} />
    </div>
  );
}

export default WorkspacePage;
