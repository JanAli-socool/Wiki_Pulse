import { expect, test } from '@playwright/test';

type WSMessage = {
  type: string;
  data: Record<string, unknown>;
};

test('streams edits through WebSocket to the dashboard and filters them', async ({ page }) => {
  const messages: WSMessage[] = [];
  const pageErrors: string[] = [];

  page.on('pageerror', (error) => pageErrors.push(error.message));
  page.on('websocket', (socket) => {
    socket.on('framereceived', ({ payload }) => {
      try {
        messages.push(JSON.parse(String(payload)) as WSMessage);
      } catch {
        return;
      }
    });
  });

  await page.goto('/');
  await expect(page.getByText('Live', { exact: true })).toBeVisible();

  const liveFeed = page.getByTestId('live-feed');
  const topPages = page.getByTestId('top-pages-table');

  await expect(liveFeed.getByText('Mars', { exact: true }).first()).toBeVisible();
  await expect(topPages.getByText('Mars', { exact: true }).first()).toBeVisible();
  await expect(page.getByTestId('edits-chart').locator('.recharts-line-curve')).toBeVisible();

  await expect.poll(() => messages.some((message) => message.type === 'edit')).toBe(true);
  await expect
    .poll(() =>
      messages.some(
        (message) =>
          message.type === 'stats' &&
          Array.isArray(message.data.top_pages) &&
          message.data.top_pages.length > 0,
      ),
    )
    .toBe(true);

  const editMessage = messages.find((message) => message.type === 'edit');
  expect(editMessage?.data).toMatchObject({
    id: expect.any(Number),
    title: expect.any(String),
    wiki: expect.any(String),
    user: expect.any(String),
    is_bot: expect.any(Boolean),
    timestamp: expect.any(String),
    vandalism: expect.objectContaining({
      verdict: expect.any(String),
      confidence: expect.any(Number),
      heuristic_flags: expect.any(Array),
    }),
  });

  const statsMessage = messages.find((message) => message.type === 'stats');
  const editsPerMinute = statsMessage?.data.edits_per_minute as unknown[];
  const statsTopPages = statsMessage?.data.top_pages as unknown[];

  expect(Array.isArray(editsPerMinute)).toBe(true);
  expect(editsPerMinute[0]).toHaveLength(2);
  expect(Array.isArray(statsTopPages)).toBe(true);
  expect(statsTopPages[0]).toHaveLength(3);

  await page.getByLabel('Filter by wiki').selectOption('frwiki');
  await expect(liveFeed.getByText('Changement climatique', { exact: true }).first()).toBeVisible();
  await expect(liveFeed.getByText('Mars', { exact: true })).toHaveCount(0);
  expect(pageErrors).toEqual([]);
});
