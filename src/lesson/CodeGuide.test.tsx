import { render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it } from 'vitest'
import type { Lab, Step } from '../course/course'
import { LabPlayer } from '../lab/LabPlayer'
import { LessonPlayer } from './LessonPlayer'

const explained = {
  names_heading: 'What each name holds',
  names: [
    { name: 'parts', what: 'an empty list, with nothing in it', value: '[]', more: "That's how it starts. The code changes it later." },
    { name: 'cfg', what: 'text, 2 lines in one string', value: 'interface Et1\n   mtu 9214', more: '' },
  ],
  pieces: ['<code>x.split()</code> chops text into a list of words.'],
}
const base = { prompt: 'Go', ...explained }
const steps: Step[] = [
  { ...base, id: 'p', type: 'predict', code: 'print(1)', options: ['1', '2'], answer: 0 },
  { ...base, id: 't', type: 'tap_fill', code: 'print({0})', tokens: ['1', '2'], answer: ['1'] },
  { ...base, id: 'r', type: 'reorder', lines: ['a = 1', 'print(a)'] },
  { ...base, id: 's', type: 'spot_bug', code: 'a = 1\nprint(b)', bug_line: 1, fixed_line: 'print(a)', explanation: 'x' },
  { ...base, id: 'a', type: 'another_way', setup: '', target: 'x', reference: 'x = 1', variants: [{ code: 'x = 2 - 1', same: true, why: 'y' }], when_to_use: 'z' },
  { ...base, id: 'c', type: 'code', starter: '', solution: '', checks: '', hints: [], alternatives: [] },
]
const lab: Lab = { ...base, id: 'l', title: 'Lab', files: {}, starter: '', solution: '', checks: '', hints: [] }
const runner = { run: async () => ({ ok: true, stdout: '', error: null, checks: [] }) }
const nothing = () => {}

async function expectGuide() {
  const names = within(screen.getByRole('region', { name: 'What each name holds' }))
  expect(names.getByText('parts')).toBeVisible()
  expect(names.getByText(/an empty list, with nothing in it/)).toHaveTextContent("an empty list, with nothing in it: []That's how it starts.")
  expect(names.getByText(/mtu 9214/)).toBeVisible()
  const piece = screen.getByText(/chops text into a list of words/)
  expect(piece).not.toBeVisible()
  await userEvent.click(screen.getByText('What each piece of code does (1)'))
  expect(piece).toBeVisible()
}

describe('what the code is made of', () => {
  it.each(steps)('is shown with a $type question', async (step) => {
    render(<LessonPlayer lesson={{ id: 'L', title: 'T', minutes: 1, steps: [step] }} runner={runner} record={nothing} onDone={nothing} onExit={nothing} />)
    await expectGuide()
  })

  it('is shown with a lab', async () => {
    render(<LabPlayer lab={lab} runner={runner} record={nothing} onDone={nothing} onExit={nothing} />)
    await expectGuide()
  })

  it('adds nothing when there is nothing to explain', () => {
    render(<LabPlayer lab={{ ...lab, names: [], pieces: [] }} runner={runner} record={nothing} onDone={nothing} onExit={nothing} />)
    expect(screen.queryByRole('region')).toBeNull()
    expect(screen.queryByText(/each piece of code/)).toBeNull()
  })
})
