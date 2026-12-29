import { expect, test } from '@playwright/test'
import { check } from './lesson1'

test('following the study plan opens its first lesson straight away, and remembers it', async ({ page }, info) => {
  test.setTimeout(120_000)
  await page.goto('./')
  await page.getByRole('button', { name: /20 XP/i }).first().click()
  const plan = page.getByRole('region', { name: /study plan/i })
  await expect(plan).toContainText('Reading a script')
  await page.screenshot({ path: info.outputPath('before.png') })
  await plan.getByRole('button', { name: /follow this plan/i }).click()
  await expect(plan).toContainText('part 1 of 4')
  await page.reload()
  await expect(plan).toContainText('Up next: The big picture first')
  await page.screenshot({ path: info.outputPath('after.png'), fullPage: true })

  await page.getByRole('button', { name: /start: the big picture first/i }).click()
  await page.getByRole('button', { name: /^continue$/i }).click()
  await page.getByRole('button', { name: /main\(\) on the last line/i }).click()
  await page.screenshot({ path: info.outputPath('choose.png'), fullPage: true })
  await check(page)
  await expect(page.getByRole('status')).toContainText(/correct!.*main\(\) sets things going/is)
  await page.screenshot({ path: info.outputPath('answered.png'), fullPage: true })
})
