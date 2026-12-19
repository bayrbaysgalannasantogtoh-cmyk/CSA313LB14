import { test, expect } from '@playwright/test';
import path from 'path';
import { pathToFileURL } from 'url';

const DEMO = process.env.DEMO ?? 'demo-v1.html';
const PAGE_URL = pathToFileURL(path.resolve(process.cwd(), DEMO)).href;

test('v1: #loginBtn локатороор нэвтрэх товчийг дарна', async ({ page }) => {
  await page.goto(PAGE_URL);
  await page.locator('#loginBtn').click();
});

test('self-healing: AI-ийн санал болгосон локатор', async ({ page }) => {
  test.skip(DEMO === 'demo-v1.html', 'v1-д form.auth-form байхгүй');
  await page.goto(PAGE_URL);
  await page.locator('form.auth-form button.btn-primary').click();
});

test('семантик локатор: getByRole', async ({ page }) => {
  await page.goto(PAGE_URL);
  await page.getByRole('button', { name: 'Нэвтрэх' }).click();
});
