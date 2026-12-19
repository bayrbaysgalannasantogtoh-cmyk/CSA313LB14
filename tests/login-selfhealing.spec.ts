import { test, expect, Locator, Page } from '@playwright/test';
import path from 'path';
import { pathToFileURL } from 'url';

const DEMO_V2 = pathToFileURL(path.resolve(process.cwd(), 'demo-v2.html')).href;

type Candidate = { strategy: string; locator: Locator };

/**
 * Self-healing хайгч: эхлээд хуучин (#loginBtn), дараа нь шинэ
 * локаторуудыг дарааллаар нь турших ба яг 1 элемент олсон эхний
 * локаторыг буцаана. Аль стратеги ажилласныг тайланд тэмдэглэнэ.
 */
async function findHealing(page: Page, candidates: Candidate[]) {
  for (const c of candidates) {
    if ((await c.locator.count()) === 1) {
      test.info().annotations.push({
        type: 'self-healing',
        description: `Ашигласан стратеги: ${c.strategy}`,
      });
      return { locator: c.locator, strategy: c.strategy };
    }
  }
  throw new Error('Нэвтрэх товчийг ямар ч стратегиар олсонгүй');
}

function loginButtonCandidates(page: Page): Candidate[] {
  return [
    { strategy: 'id (хуучин v1)', locator: page.locator('#loginBtn') },
    {
      strategy: 'role + name',
      locator: page.getByRole('button', { name: 'Нэвтрэх', exact: true }),
    },
    {
      strategy: 'form + role + name',
      locator: page
        .locator('form.auth-form')
        .getByRole('button', { name: 'Нэвтрэх', exact: true }),
    },
    {
      strategy: 'form + submit',
      locator: page.locator('form.auth-form button[type="submit"]'),
    },
  ];
}

test.describe('demo-v2: нэвтрэх товч', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto(DEMO_V2);
  });

  test('хуучин #loginBtn локатор v2-д олдохгүй байх ёстой', async ({ page }) => {
    await expect(page.locator('#loginBtn')).toHaveCount(0);
  });

  test('шинэ role локатор яг нэг товч олно', async ({ page }) => {
    const btn = page.getByRole('button', { name: 'Нэвтрэх', exact: true });
    await expect(btn).toHaveCount(1);
    await expect(btn).toBeVisible();
    await expect(btn).toBeEnabled();
    await expect(btn).toHaveAttribute('type', 'submit');
  });

  test('self-healing: #loginBtn устсан ч нэвтрэх товчийг олж, дарна', async ({ page }) => {
    const { locator, strategy } = await findHealing(page, loginButtonCandidates(page));

    // Хуучин id ажиллахгүй тул дараагийн стратеги руу шилжсэн байх ёстой
    expect(strategy).not.toBe('id (хуучин v1)');

    await page.getByPlaceholder('И-мэйл хаяг').fill('user@example.com');
    await page.getByPlaceholder('Нууц үг').fill('abcd1234');

    // Form submit хийхэд хуудас дахин ачаалагдахаас сэргийлж, submit-ийг барина
    await page.evaluate(() => {
      document.querySelector('form.auth-form')!.addEventListener('submit', (e) => {
        e.preventDefault();
        (window as any).__submitted = true;
      });
    });

    await locator.click();

    expect(await page.evaluate(() => (window as any).__submitted)).toBe(true);
  });
});
