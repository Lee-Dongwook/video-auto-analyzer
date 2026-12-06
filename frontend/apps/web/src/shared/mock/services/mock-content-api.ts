import type {
  TitleGenerationRequest,
  TitleGenerationResponse,
} from "@/entities/content/api/types";

import { mockTitles } from "../data/content";
import { delay } from "../utils";

export const mockContentApi = {
  async generateTitles(
    request: TitleGenerationRequest,
  ): Promise<TitleGenerationResponse> {
    await delay(700);

    const count = Math.min(Math.max(request.count ?? 5, 1), 10);

    return {
      titles: mockTitles.slice(0, count),
    };
  },
};
