import type { EngineInterface, Register } from 'claude-code'

import {
  COLOR,
  ICON,
  byCost,
  clip,
  columns,
  costPerDay,
  count,
  gauge,
  modelColor,
  money,
  projectFor,
  sumCost,
  window,
  type Project,
  type Report,
  type Tokens,
} from '../lib/report'

const PANE = 'code-projects'
const TITLE = 'Code projects'
const SHOWN_SESSIONS = 10
const SHOWN_PROJECTS = 20
const CHART_ROWS = 6

type View = 'local' | 'global'

type State = {
  view: View
  cwd: string
  days: number
  report: Report | null
  status: string | null
}

// Reads what the last run of report.py left, so the pane can draw at once.
async function load($: EngineInterface, state: State, view: View) {
  state.view = view
  state.cwd = await $.session.cwd()
  const set = await $.settings.read({ key: 'cleanupPeriodDays' })
  state.days = typeof set === 'number' && set > 0 ? set : 30
  const home = await $.env.get('HOME')
  const path = `${home}/.cache/code-projects/report.json`
  if (await $.fs.exists(path)) {
    state.report = JSON.parse(String(await $.fs.read(path))) as Report
  }
}

// report.py can take a while on a cold cache, so nothing waits for this.
async function refresh($: EngineInterface, state: State) {
  state.status = 'Reading transcripts'
  await $.ui.invalidate('ui.render')
  try {
    const done = await $.process.run(
      [
        'uv',
        'run',
        '-q',
        '--no-project',
        '--script',
        `${$.plugin.root}/scripts/report.py`,
        '--days',
        String(state.days),
      ],
      { timeoutMs: 600_000 },
    )
    if (done.exitCode === 0) {
      state.report = JSON.parse(done.stdout) as Report
      state.status = null
    } else {
      state.status = `report.py failed: ${done.stderr.trim().split('\n').pop()}`
    }
  } catch (error) {
    // Shown in the pane, because nothing awaits this refresh.
    state.status = `report.py did not run: ${String(error)}`
  }
  await $.ui.invalidate('ui.render')
}

export const register: Register = on => {
  const state: State = { view: 'global', cwd: '', days: 30, report: null, status: null }

  on('session.start', async ($, e, next) => {
    await $.command.register({
      name: 'local-dash',
      description: 'Tokens and cost of the project in this directory',
    })
    await $.command.register({
      name: 'global-dash',
      description: 'Tokens and cost of every project on this Mac',
    })

    return next(e)
  })

  on('command.run', { command: 'local-dash' }, async $ => {
    await load($, state, 'local')
    await $.ui.open({ id: PANE, title: TITLE })
    void refresh($, state)

    return { text: 'Local dashboard opened.' }
  })

  on('command.run', { command: 'global-dash' }, async $ => {
    await load($, state, 'global')
    await $.ui.open({ id: PANE, title: TITLE })
    void refresh($, state)

    return { text: 'Global dashboard opened.' }
  })

  on('ui.render', { component: 'Pane', requestId: PANE }, async ($, e) => {
    const { Box, Text, Button } = $.ui.resolve(e)
    // A card takes a border and one column of padding on each side.
    const inner = Math.max(40, e.props.bodyColumns - 4)
    const show = async (next: View) => {
      state.view = next
      await $.ui.invalidate('ui.render')
    }
    const card = (color: string, icon: string, title: string, children: unknown, aside = '') => (
      <Box flexDirection="column" borderStyle="round" borderColor={color} paddingX={1}>
        <Box flexDirection="row" justifyContent="space-between">
          <Text bold color={color}>
            {icon} {title}
          </Text>
          <Text color={COLOR.comment}>{aside}</Text>
        </Box>
        {children}
      </Box>
    )
    const meter = (value: number, most: number, width: number, color: string) => {
      const [filled, empty] = gauge(value, most, width)

      return [<Text color={color}>{filled}</Text>, <Text color={COLOR.line}>{empty}</Text>]
    }
    const flow = (tokens: Tokens) => {
      const parts = [
        [ICON.input, 'in', tokens.input, COLOR.cyan],
        [ICON.output, 'out', tokens.output, COLOR.orange],
        [ICON.read, 'cache read', tokens.cache_read, COLOR.purple],
        [ICON.write, 'cache write', tokens.cache_write_5m + tokens.cache_write_1h, COLOR.yellow],
      ] as const

      return (
        <Box flexDirection="row" flexWrap="wrap" columnGap={3}>
          {parts.map(([icon, name, value, color]) => (
            <Text>
              <Text color={color}>
                {icon} {count(value)}
              </Text>
              <Text color={COLOR.comment}> {name}</Text>
            </Text>
          ))}
        </Box>
      )
    }
    const daily = (projects: readonly Project[], report: Report) => {
      const days = window(costPerDay(projects), report.generated_at, Math.min(report.days, inner))
      const thick = days.length * 2 <= inner ? 2 : 1
      const most = Math.max(0, ...days.map(([, usd]) => usd))
      const first = days[0][0].slice(5)
      const last = days[days.length - 1][0].slice(5)

      return card(
        COLOR.cyan,
        ICON.chart,
        'Cost per day',
        [
          ...columns(
            days.map(([, usd]) => usd),
            CHART_ROWS,
            thick,
          ).map((row, index) => (
            <Text color={index < 2 ? COLOR.pink : index < 4 ? COLOR.purple : COLOR.cyan}>{row}</Text>
          )),
          <Text color={COLOR.comment}>
            {first}
            {last.padStart(Math.max(6, days.length * thick - first.length))}
          </Text>,
        ],
        `peak ${money(most)}`,
      )
    }
    const hero = (icon: string, name: string, usd: number | null, label: string, rest: unknown) =>
      card(
        COLOR.pink,
        icon,
        name,
        [
          <Text bold color={COLOR.green}>
            {money(usd)}
          </Text>,
          rest,
        ],
        label,
      )

    const overview = (report: Report) => {
      const projects = byCost(report.projects)
      const most = projects[0]?.cost_usd ?? 0
      const names = Math.min(28, Math.floor(inner * 0.4))
      const bars = Math.max(6, Math.min(30, inner - names - 22))
      const total = (key: keyof Tokens) => projects.reduce((sum, p) => sum + p.tokens[key], 0)
      const backup = report.last_backup?.slice(0, 16).replace('T', ' ')

      return [
        hero(ICON.globe, 'All projects', sumCost(projects), `last ${report.days} days`, [
          flow({
            input: total('input'),
            output: total('output'),
            cache_read: total('cache_read'),
            cache_write_5m: total('cache_write_5m'),
            cache_write_1h: total('cache_write_1h'),
          }),
          <Text color={backup ? COLOR.green : COLOR.red}>
            {ICON.backup} Last backup: {backup ?? 'none'}
          </Text>,
        ]),
        card(
          COLOR.orange,
          ICON.folder,
          'Projects',
          projects.slice(0, SHOWN_PROJECTS).map(p => (
            <Text>
              <Text>{clip(p.name, names)} </Text>
              <Text color={COLOR.green}>{money(p.cost_usd).padStart(9)} </Text>
              {meter(p.cost_usd ?? 0, most, bars, COLOR.orange)}
              <Text color={COLOR.comment}> {count(p.tokens.output).padStart(6)} out</Text>
            </Text>
          )),
          `${projects.length} total`,
        ),
        daily(projects, report),
      ]
    }

    const detail = (report: Report, project: Project) => {
      const models = byCost(project.models)
      const total = project.cost_usd ?? 0
      const names = Math.min(20, Math.max(...models.map(m => m.model.length - 'claude-'.length), 6))
      const bars = Math.max(6, Math.min(30, inner - names - 20))
      const sessions = project.sessions.slice(0, SHOWN_SESSIONS)
      const dearest = Math.max(0, ...sessions.map(s => s.cost_usd ?? 0))

      return [
        hero(ICON.folder, project.name, project.cost_usd, `last ${report.days} days`, [
          flow(project.tokens),
          <Box flexDirection="row" flexWrap="wrap" columnGap={3}>
            <Text color={COLOR.cyan}>
              {ICON.agents} {money(project.subagent_cost_usd)} subagents
            </Text>
            <Text color={COLOR.pink}>
              {ICON.advisor} {money(project.advisor_cost_usd)} advisor
            </Text>
            <Text color={COLOR.yellow}>
              {ICON.memory} {project.memory_files} memory files
            </Text>
          </Box>,
        ]),
        card(
          COLOR.purple,
          ICON.model,
          'Models',
          models.map(m => (
            <Text>
              <Text color={modelColor(m.model)}>{clip(m.model.replace('claude-', ''), names)} </Text>
              <Text color={COLOR.green}>{money(m.cost_usd).padStart(9)} </Text>
              {meter(m.cost_usd ?? 0, total, bars, modelColor(m.model))}
              <Text color={COLOR.comment}>
                {' '}
                {`${total > 0 ? Math.round(((m.cost_usd ?? 0) / total) * 100) : 0}%`.padStart(4)}
              </Text>
            </Text>
          )),
        ),
        daily([project], report),
        card(
          COLOR.green,
          ICON.sessions,
          'Sessions',
          sessions.map(s => (
            <Text>
              <Text color={COLOR.comment}>
                {s.date.slice(5)} {s.id.slice(0, 8)}{' '}
              </Text>
              <Text color={COLOR.green}>{money(s.cost_usd).padStart(9)} </Text>
              {meter(s.cost_usd ?? 0, dearest, 8, COLOR.green)}
              <Text color={COLOR.orange}>
                {' '}
                {ICON.output} {count(s.tokens.output).padStart(6)}
              </Text>
              <Text color={COLOR.purple}>
                {'  '}
                {ICON.read} {count(s.tokens.cache_read).padStart(6)}
              </Text>
            </Text>
          )),
          `newest ${sessions.length} of ${project.sessions.length}`,
        ),
      ]
    }

    const body = () => {
      const { report, view, cwd } = state
      if (!report) return <Text color={COLOR.comment}>No figures yet.</Text>
      if (view === 'global') return overview(report)
      const project = projectFor(report, cwd)
      if (project) return detail(report, project)

      return (
        <Text color={COLOR.orange}>
          {ICON.warning} No usage recorded for {cwd}, last {report.days} days.
        </Text>
      )
    }

    return (
      <Box flexDirection="column">
        <Box flexDirection="row" columnGap={2}>
          <Button key="local" hotkey="l" label={`${ICON.folder} Local`} onPress={() => show('local')} />
          <Button key="global" hotkey="g" label={`${ICON.globe} Global`} onPress={() => show('global')} />
          {state.status !== null && (
            <Text color={COLOR.yellow}>
              {ICON.reading} {state.status}
            </Text>
          )}
        </Box>
        {body()}
        {state.report && (
          <Text color={COLOR.comment}>
            Estimates at API list prices as of {state.report.prices_as_of}.
            {state.report.unpriced_models.length > 0
              ? ` No price for ${state.report.unpriced_models.join(', ')}.`
              : ''}
          </Text>
        )}
      </Box>
    )
  })
}
