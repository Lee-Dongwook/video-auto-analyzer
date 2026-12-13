import { defineConfig, devices } from "@playwright/test";

const baseURL = process.env.E2E_API_URL ?? "http://127.0.0.1:8000";

export default defineConfig({
  testDir: "./e2e",

  fullyParallel: false,
  forbidOnly: Boolean(process.env.CI),
  retries: process.env.CI ? 1 : 0,
  workers: 1,

  reporter: [
    ["list"],
    ["html", { outputFolder: "playwright-report", open: "never" }],
  ],

  timeout: 60_000,
  expect: {
    timeout: 10_000,
  },

  use: {
    baseURL,
    trace: "retain-on-failure",
    screenshot: "only-on-failure",
    video: "retain-on-failure",
  },

  projects: [
    {
      name: "api",
      testMatch: "**/*.spec.ts",
    },
    {
      name: "chromium",
      testMatch: "**/*.browser.spec.ts",
      use: { ...devices["Desktop Chrome"] },
    },
  ],
});
