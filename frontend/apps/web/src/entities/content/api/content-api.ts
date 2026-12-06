import { apiClient } from "@/shared/api/client";
import { env } from "@/shared/config/env";
import { mockContentApi } from "@/shared/mock/services/mock-content-api";

import type { TitleGenerationRequest, TitleGenerationResponse } from "./types";

export const contentApi = {
  generateTitles(
    request: TitleGenerationRequest,
  ): Promise<TitleGenerationResponse> {
    if (env.useMock) return mockContentApi.generateTitles(request);

    return apiClient("/content/titles", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(request),
    });
  },
};
