import { expect, mock, test } from 'claude-code/testing'
import fixture from './report-fixture'

const PANE = {
  plugin: 'code-projects',
  component: 'Pane',
  requestId: 'code-projects',
  surface: 'terminal',
  props: {
    title: 'Code projects',
    isFocused: false,
    bodyColumns: 80,
    placement: 'dock',
    scroll: { offset: 0, bodyRows: 200 },
    view: {},
  },
} as const

type World = { cwd?: string; isPending?: boolean }

// Stands in for the engine: no cleanupPeriodDays, a cached report and a
// report.py that answers with the same figures unless it is left pending.
function engine(on: Parameters<Parameters<typeof test>[1]>[1], world: World = {}) {
  const opened: string[] = []
  const ran: string[] = []
  const report = JSON.stringify(fixture)
  mock.env(on, { HOME: '/h' })
  on('command.register', (_, e) => ({ value: { command: (e as { name: string }).name } }))
  on('ui.open', (_, e) => {
    opened.push((e as { id: string }).id)
    return { value: { isPlaced: true } }
  })
  on('ui.invalidate', () => ({ value: undefined }))
  on('settings.read', () => ({ value: {} }))
  on('session.cwd', () => ({ value: world.cwd ?? '/w/alpha' }))
  on('session.start', (_, e) => ({ cwd: e.cwd }))
  on('turn.complete', (_, e) => ({ text: (e as { answer: string }).answer }))
  on('fs.exists', () => ({ value: true }))
  on('fs.read', () => ({ value: report }))
  on('process.run', (_, e) => {
    ran.push((e as { argv: string[] }).argv.join(' '))
    return world.isPending
      ? (new Promise(() => {}) as never)
      : {
          value: {
            exitCode: 0,
            stdout: report,
            stderr: '',
            isStdoutTruncated: false,
            isStderrTruncated: false,
          },
        }
  })
  on('classic.SessionStart', () => ({}) as never)
  return { opened, ran }
}

async function drawn($: Parameters<Parameters<typeof test>[1]>[0]): Promise<string> {
  const ui = await $.ui.mount(PANE)
  const rows = await ui.findAll({ type: 'Text' })
  await ui.unmount()
  return rows.map(row => row.text).join('\n')
}

test('AC-5 the pane says last 30 days when the setting is unset', async ($, on) => {
  const { ran } = engine(on)
  await $.command.run({ command: 'local-dash', args: '' } as never)
  expect(await drawn($)).toMatch(/last 30 days/i)
  expect(ran.join('\n')).toMatch(/scripts\/report\.py --days 30/)
})

test('AC-6 nothing opens a pane until a command is run', async ($, on) => {
  const { opened } = engine(on)
  await $.session.start({ cwd: '/w/alpha', surface: 'terminal', isInteractive: true })
  await $.session.start({ cwd: '/w/alpha', surface: 'terminal', isInteractive: true })
  await $.classic.SessionStart({ source: 'resume' } as never)
  await drawn($)
  await $.turn.complete({ answer: 'done', reason: 'answer' } as never)
  expect(opened).toEqual([])
  await $.command.run({ command: 'global-dash', args: '' } as never)
  expect(opened).toEqual(['code-projects'])
})

test('AC-7 local-dash shows the project above the working directory', async ($, on) => {
  engine(on, { cwd: '/w/alpha/src/deep' })
  await $.command.run({ command: 'local-dash', args: '' } as never)
  const text = await drawn($)
  expect(text).toMatch(/alpha/)
  expect(text).not.toMatch(/beta/)
  expect(text).toMatch(/\$5\.00/)
})

test('AC-7 local-dash follows the working directory to another project', async ($, on) => {
  engine(on, { cwd: '/w/beta/src' })
  await $.command.run({ command: 'local-dash', args: '' } as never)
  const text = await drawn($)
  expect(text).toMatch(/beta/)
  expect(text).not.toMatch(/alpha/)
  expect(text).toMatch(/\$12\.00/)
})

test('AC-29 global-dash lists projects by cost with the backup time', async ($, on) => {
  engine(on)
  await $.command.run({ command: 'global-dash', args: '' } as never)
  const text = await drawn($)
  expect(text.indexOf('beta')).toBeGreaterThan(-1)
  expect(text.indexOf('alpha')).toBeGreaterThan(text.indexOf('beta'))
  expect(text).toMatch(/last backup/i)
  expect(text).toMatch(/2026-12-09/)
})

test('AC-30 cached figures show while report.py is still running', async ($, on) => {
  const { ran } = engine(on, { isPending: true })
  await $.command.run({ command: 'global-dash', args: '' } as never)
  const text = await drawn($)
  expect(text).toMatch(/\$12\.00/)
  expect(text).toMatch(/\$5\.00/)
  expect(ran.join('\n')).toMatch(/report\.py/)
})
