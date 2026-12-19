import { defineConfig, devices } from '@playwright/test';

export default defineConfig({
  testDir: './tests_pw',
  reporter: 'list',                      // html биш: терминалыг түгжихгүй
  use: { actionTimeout: 10_000 },        // 10 сек
  projects: [{ name: 'chromium', use: { ...devices['Desktop Chrome'] } }],
});
