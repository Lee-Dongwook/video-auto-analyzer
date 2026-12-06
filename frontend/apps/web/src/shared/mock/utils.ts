export const MOCK_PROJECT_ID = "00000000-0000-4000-8000-000000000001";
export const MOCK_VIDEO_ID = "00000000-0000-4000-8000-000000000002";
export const MOCK_TIMELINE_ID = "00000000-0000-4000-8000-000000000003";

export const delay = (ms = 300) =>
  new Promise<void>((resolve) => setTimeout(resolve, ms));

export function createMockId(): string {
  return crypto.randomUUID();
}

export function clone<T>(value: T): T {
  return structuredClone(value);
}
