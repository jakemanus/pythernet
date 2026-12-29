import { expect, test } from '@playwright/test'
import { check, replaceCode } from './lesson1'

test('shell lessons run real commands on real files, and a wrong one says what was printed', async ({ page }, info) => {
  test.setTimeout(120_000)
  await page.goto('./')
  await expect(page.getByRole('button', { name: /start: print and variables/i })).toBeVisible()
  await page.evaluate(async () => {
    const db = await new Promise<IDBDatabase>((ok, bad) => {
      const r = indexedDB.open('packet-pushers')
      r.onsuccess = () => ok(r.result)
      r.onerror = () => bad(r.error)
    })
    const store = db.transaction('events', 'readwrite').objectStore('events')
    const at = new Date().toISOString()
    store.add({ id: 'goal', at, type: 'goal_set', goal: 20 })
    for (const unitId of ['access', 'distribution', 'csvfiles', 'reading']) store.add({ id: unitId, at, type: 'unit_tested_out', unitId })
    for (const labId of ['lab-csv-subnets', 'lab-reading-handover']) store.add({ id: labId, at, type: 'lab_completed', labId })
    await new Promise((ok) => (store.transaction.oncomplete = ok))
    db.close()
  })
  await page.reload()
  await page.getByRole('button', { name: /continue: find lines with grep/i }).click()
  await expect(page.getByText('Ethernet16 admin-down 100G none').first()).toBeVisible()
  await page.screenshot({ path: info.outputPath('explain.png') })
  await page.getByRole('button', { name: /^continue$/i }).click()

  await page.getByRole('button', { name: '3', exact: true }).click()
  await check(page)
  await page.getByRole('button', { name: /^continue$/i }).click()
  await page.getByRole('button', { name: /^continue$/i }).click() // the second explanation

  await page.getByRole('button', { name: '-E', exact: true }).click()
  await page.getByRole('button', { name: 'leaf1|leaf3', exact: true }).click()
  await page.screenshot({ path: info.outputPath('tap.png'), fullPage: true })
  await check(page)
  await page.getByRole('button', { name: /^continue$/i }).click()
  await page.getByRole('button', { name: /^line 2:/i }).click()
  await check(page)
  await page.getByRole('button', { name: /^continue$/i }).click()

  await expect(page.getByRole('button', { name: 'Insert |' })).toBeVisible()
  await replaceCode(page, 'grep -c spine ports.txt')
  await check(page)
  await expect(page.locator('.result__checks')).toContainText('got 2, expected 4', { timeout: 60_000 })
  await page.screenshot({ path: info.outputPath('fail.png'), fullPage: true })
  await replaceCode(page, 'grep -v spine ports.txt | wc -l')
  await check(page)
  await expect(page.getByText(/all checks passed/i)).toBeVisible()
  await page.screenshot({ path: info.outputPath('code.png'), fullPage: true })
})
