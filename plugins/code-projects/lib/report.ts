// The report contract of scripts/report.py and the figures the views need.

export type Tokens = {
  input: number
  output: number
  cache_read: number
  cache_write_5m: number
  cache_write_1h: number
}

export type Part = { tokens: Tokens; cost_usd: number | null }

export type Project = Part & {
  name: string
  directories: readonly string[]
  roots: readonly string[]
  subagent_cost_usd: number
  advisor_cost_usd: number
  memory_files: number
  models: ReadonlyArray<Part & { model: string }>
  days: ReadonlyArray<Part & { date: string }>
  sessions: ReadonlyArray<Part & { id: string; date: string }>
}

export type Report = {
  version: number
  days: number
  generated_at: string
  prices_as_of: string
  unpriced_models: readonly string[]
  last_backup: string | null
  projects: readonly Project[]
}

export const money = (usd: number | null): string =>
  usd === null ? 'unpriced' : `$${usd.toFixed(2)}`

export function count(value: number): string {
  if (value >= 1e9) return `${(value / 1e9).toFixed(1)}B`
  if (value >= 1e6) return `${(value / 1e6).toFixed(1)}M`
  if (value >= 1e3) return `${(value / 1e3).toFixed(1)}k`

  return String(value)
}

export const tokenLine = (t: Tokens): string =>
  `${count(t.input)} in, ${count(t.output)} out, ${count(t.cache_read)} cache read, ` +
  `${count(t.cache_write_5m + t.cache_write_1h)} cache write`

export const byCost = <T extends Part>(parts: readonly T[]): T[] =>
  [...parts].sort((a, b) => (b.cost_usd ?? 0) - (a.cost_usd ?? 0))

export const sumCost = (parts: readonly Part[]): number =>
  parts.reduce((sum, part) => sum + (part.cost_usd ?? 0), 0)

// The project whose recorded root is the directory or its nearest ancestor.
export function projectFor(report: Report, cwd: string): Project | undefined {
  let found: Project | undefined
  let length = -1
  for (const project of report.projects) {
    for (const root of project.roots) {
      const isInside = cwd === root || cwd.startsWith(`${root}/`)
      if (isInside && root.length > length) {
        found = project
        length = root.length
      }
    }
  }

  return found
}

export function costPerDay(projects: readonly Project[]): Array<[string, number]> {
  const days = new Map<string, number>()
  for (const project of projects) {
    for (const day of project.days) {
      days.set(day.date, (days.get(day.date) ?? 0) + (day.cost_usd ?? 0))
    }
  }

  return [...days].sort(([a], [b]) => a.localeCompare(b))
}

// The Dracula palette.
export const COLOR = {
  comment: '#6272a4',
  line: '#44475a',
  cyan: '#8be9fd',
  green: '#50fa7b',
  orange: '#ffb86c',
  pink: '#ff79c6',
  purple: '#bd93f9',
  red: '#ff5555',
  yellow: '#f1fa8c',
} as const

// Nerd Font glyphs, all from the Font Awesome range every patched font carries.
export const ICON = {
  folder: '\uf07b',
  globe: '\uf0ac',
  input: '\uf090',
  output: '\uf08b',
  read: '\uf1c0',
  write: '\uf0c7',
  agents: '\uf0c0',
  advisor: '\uf0eb',
  memory: '\uf02d',
  model: '\uf2db',
  chart: '\uf080',
  sessions: '\uf086',
  backup: '\uf0ee',
  reading: '\uf021',
  warning: '\uf071',
} as const

export function modelColor(model: string): string {
  if (model.includes('opus')) return COLOR.purple
  if (model.includes('sonnet')) return COLOR.orange
  if (model.includes('haiku')) return COLOR.cyan
  if (model.includes('fable')) return COLOR.pink

  return COLOR.green
}

// The filled and the empty part of a gauge, so each can take its own colour.
export function gauge(value: number, most: number, width: number): [string, string] {
  const filled = most > 0 && value > 0 ? Math.max(1, Math.round((value / most) * width)) : 0

  return ['▰'.repeat(filled), '▱'.repeat(width - filled)]
}

export const clip = (words: string, width: number): string =>
  words.length > width ? `${words.slice(0, width - 1)}…` : words.padEnd(width)

// One value for each of the `days` calendar days that end on `end`.
export function window(
  series: ReadonlyArray<[string, number]>,
  end: string,
  days: number,
): Array<[string, number]> {
  const known = new Map(series)
  const last = Date.parse(`${end.slice(0, 10)}T00:00:00Z`)

  return Array.from({ length: days }, (_, index) => {
    const date = new Date(last - (days - 1 - index) * 86_400_000).toISOString().slice(0, 10)

    return [date, known.get(date) ?? 0]
  })
}

// A column chart, top row first, in eighths of a character cell.
export function columns(values: readonly number[], height: number, thick: number): string[] {
  const most = Math.max(0, ...values)
  const eighths = values.map(value =>
    value > 0 ? Math.max(1, Math.round((value / most) * height * 8)) : 0,
  )

  return Array.from({ length: height }, (_, row) =>
    eighths
      .map(filled => {
        const here = Math.min(8, Math.max(0, filled - (height - 1 - row) * 8))

        return (here === 0 ? ' ' : '▁▂▃▄▅▆▇█'[here - 1]).repeat(thick)
      })
      .join(''),
  )
}
