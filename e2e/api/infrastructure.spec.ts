import { test, expect } from "../fixtures/test";

test.describe("API Infrastructure", () => {
  test("FastAPI OpenAPI schema is accessible", async ({ request }) => {
    const response = await request.get("/openapi.json");

    expect(response.status()).toBe(200);

    const schema = await response.json();

    expect(schema.openapi).toBeDefined();
    expect(schema.paths).toBeDefined();
    expect(Object.keys(schema.paths).length).toBeGreaterThan(0);
  });
});
