import { useMutation } from "@tanstack/react-query";

import { contentApi } from "../api/content-api";
import type { TitleGenerationRequest } from "../api/types";

export function useGenerateTitles() {
  return useMutation({
    mutationFn: (request: TitleGenerationRequest) =>
      contentApi.generateTitles(request),
  });
}
