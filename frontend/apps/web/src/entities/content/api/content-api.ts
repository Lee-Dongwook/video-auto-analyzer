import { apiClient } from "@/shared/api/client";

import type { TitleGenerationRequest, TitleGenerationResponse } from "./types";

export const contentApi = {
  generateTitles(
    request: TitleGenerationRequest,
  ): Promise<TitleGenerationResponse> {
    return apiClient("/content/titles", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(request),
    });
  },
};
