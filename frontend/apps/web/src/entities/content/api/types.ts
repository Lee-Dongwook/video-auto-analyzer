export interface TitleGenerationRequest {
  video_description: string;
  tone?: string;
  count?: number;
}

export interface TitleGenerationResponse {
  titles: string[];
}
