import { test, expect } from '@playwright/test';
import fs from 'node:fs';

const models = JSON.parse(fs.readFileSync(new URL('../src/data/models.json', import.meta.url), 'utf8'));
const withValues = models.find((m) => m.has_values);

test('catalogue lists every record and filters by search', async ({ page }) => {
  await page.goto('/');
  const rows = page.locator('#cat tbody tr');
  await expect(rows).toHaveCount(models.length);
  await page.getByLabel('Search title, author, repository or package').fill('heemod');
  const visible = page.locator('#cat tbody tr:not([hidden])');
  const n = await visible.count();
  expect(n).toBeGreaterThan(0);
  expect(n).toBeLessThan(models.length);
  await expect(page.locator('#count')).toContainText(`${n} of ${models.length}`);
  await page.getByRole('button', { name: 'Clear filters' }).first().click();
  await expect(page.locator('#cat tbody tr:not([hidden])')).toHaveCount(models.length);
});

test('catalogue shows an empty state and recovers', async ({ page }) => {
  await page.goto('/?q=zzzzzzzz');
  await expect(page.locator('#empty')).toBeVisible();
  await page.locator('#reset2').click();
  await expect(page.locator('#empty')).toBeHidden();
});

test('catalogue sorts by lines of R', async ({ page, isMobile }) => {
  await page.goto('/');
  const loc = async () => Number(await page.locator('#cat tbody tr').first().getAttribute('data-loc'));
  if (isMobile) {                       // on a phone the column headers are replaced by a select
    await page.getByLabel('Sort by').selectOption('loc:descending');
    const top = await loc();
    await page.getByLabel('Sort by').selectOption('label:ascending');
    expect(top).toBeGreaterThan(await loc());
    return;
  }
  const th = page.locator('th', { has: page.getByRole('button', { name: 'Lines of R' }) });
  await page.getByRole('button', { name: 'Lines of R' }).click();
  await expect(th).toHaveAttribute('aria-sort', 'ascending');
  const first = await loc();
  await page.getByRole('button', { name: 'Lines of R' }).click();
  await expect(th).toHaveAttribute('aria-sort', 'descending');
  expect(await loc()).toBeGreaterThanOrEqual(first);
});

test('a catalogue cell opens the evidence for that value', async ({ page }) => {
  const m = models.find((x) => x.license && x.has_code);
  await page.goto('/');
  await page.locator(`a.cell[href$="/models/${m.id}/#v-license-repo"]`).click();
  await expect(page.locator('#v-license-repo')).toHaveAttribute('data-open', '');
  await expect(page.locator('#v-license-repo .evidence')).toBeVisible();
});

test('column headers stay in view while scrolling the catalogue', async ({ page, isMobile }) => {
  test.skip(isMobile, 'no column headers on a phone');
  await page.goto('/');
  await page.mouse.wheel(0, 2500);
  await page.waitForTimeout(200);
  const box = await page.locator('#cat thead th').first().boundingBox();
  expect(box.y).toBeGreaterThanOrEqual(0);
  expect(box.y).toBeLessThan(60);
});

test('framework packages can be left out', async ({ page }) => {
  await page.goto('/');
  await page.getByLabel('Include framework packages').uncheck();
  await expect(page.locator('#cat tbody tr:not([hidden])')).toHaveCount(models.filter((m) => m.cls === 'model').length);
});

test('a model page unfolds the evidence behind a value', async ({ page }) => {
  const m = withValues || models.find((x) => x.has_code);
  await page.goto(`/models/${m.id}/`);
  await expect(page.getByRole('heading', { level: 1 })).toHaveText(m.label);
  const head = page.locator('.vrow__head:not([disabled])').first();
  await expect(head).toHaveAttribute('aria-expanded', 'false');
  await head.click();
  await expect(head).toHaveAttribute('aria-expanded', 'true');
  await expect(page.locator('.vrow[data-open] .evidence').first()).toBeVisible();
  await head.press('Enter');
  await expect(head).toHaveAttribute('aria-expanded', 'false');
});

test('every model page builds', async ({ request }) => {
  for (const m of models) {
    const r = await request.get(`/models/${m.id}/`);
    expect(r.status(), `record ${m.id}`).toBe(200);
  }
});

test('explore page has charts with table views', async ({ page }) => {
  await page.goto('/explore/');
  expect(await page.locator('figure.figure svg').count()).toBeGreaterThanOrEqual(5);
  const d = page.locator('details.chart-table').first();
  await d.locator('summary').click();
  await expect(d.locator('table')).toBeVisible();
});

test('methods page lists the sources and the codebook', async ({ page }) => {
  await page.goto('/methods/');
  await expect(page.getByText('MEDLINE (Ovid)')).toBeVisible();
  await expect(page.locator('#codebook')).toBeVisible();
});

test('review mode records a decision and keeps it after reload', async ({ page }) => {
  test.skip(!withValues, 'no extracted values in the data yet');
  await page.goto(`/review/?record=${withValues.id}`);
  const row = page.locator('.rv').first();
  await expect(row).toBeVisible();
  await row.getByRole('button', { name: 'Wrong' }).click();          // refused: no initials yet
  await expect(page.locator('#progress')).toContainText('Enter your initials first');
  await page.getByLabel('Your initials').fill('TT');
  await row.getByRole('button', { name: 'Wrong' }).click();
  await row.getByPlaceholder('Corrected value').fill('test value');
  await expect(page.locator('#progress')).toContainText(': 1 of');
  await page.reload();
  await expect(page.locator('.rv').first().getByRole('button', { name: 'Wrong' })).toHaveAttribute('aria-pressed', 'true');
  await expect(page.locator('.rv').first().getByPlaceholder('Corrected value')).toHaveValue('test value');
});

test('pages have no horizontal overflow and one h1', async ({ page }) => {
  for (const path of ['/', `/models/${models[0].id}/`, '/explore/', '/methods/', '/review/']) {
    await page.goto(path);
    await expect(page.locator('h1')).toHaveCount(1);
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
    expect(overflow, `horizontal overflow on ${path}`).toBeLessThanOrEqual(1);
  }
});
