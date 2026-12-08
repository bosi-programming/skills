import type { ProcessRunResult, PromptBox, PromptFilled } from 'claude-code'
import { applyCandidates } from './completion.ts'

const BASHES = ['/opt/homebrew/bin/bash', '/usr/local/bin/bash', '/bin/bash']
const MAX_OPTIONS = 20

export type Deps = {
  plugin: { root: string }
  prompt: {
    read: () => Promise<PromptBox>
    fill: (e: { text: string; cursor?: number; mode?: 'replace' | 'insert' }) => Promise<PromptFilled>
  }
  process: { run: (argv: readonly string[], init?: { timeoutMs?: number }) => Promise<ProcessRunResult> }
  ui: { status: (text: string | undefined) => void }
}

type KeyEvent = { component: string; key: string; action?: string }
type Next<E, R> = (e: E) => Promise<R>

const statusOf = (options: readonly string[]) => {
  if (options.length === 0) return undefined
  const shown = options.slice(0, MAX_OPTIONS).join('  ')
  const hidden = options.length - MAX_OPTIONS
  return hidden > 0 ? `${shown}  (+${hidden})` : shown
}

export const createShellComplete = () => {
  let isShell = false
  let bash: string | undefined

  const findBash = async ($: Deps) => {
    if (bash) return bash
    for (const candidate of BASHES) {
      const { exitCode } = await $.process.run(['test', '-x', candidate])
      if (exitCode === 0) return (bash = candidate)
    }
    return (bash = '/bin/bash')
  }

  let pending: Promise<void> = Promise.resolve()

  const complete = async ($: Deps, box: PromptBox) => {
    const line = box.text.slice(0, box.cursor)
    const { stdout } = await $.process.run([await findBash($), `${$.plugin.root}/scripts/complete.bash`, line], {
      timeoutMs: 3000,
    })
    const completed = applyCandidates(box, stdout.split('\n').filter(Boolean))
    if (!completed) return
    const now = await $.prompt.read()
    if (now.text !== box.text || now.cursor !== box.cursor) return
    if (completed.insert !== undefined) {
      if (completed.insert) await $.prompt.fill({ text: completed.insert, mode: 'insert' })
    } else {
      await $.prompt.fill({ text: `!${completed.text}`, cursor: completed.cursor + 1, mode: 'replace' })
    }
    $.ui.status(statusOf(completed.options))
  }

  return {
    leaveShell: () => {
      isShell = false
    },

    settled: () => pending,

    key: async <E extends KeyEvent, R>($: Deps, e: E, next: Next<E, R>): Promise<R | {}> => {
      if (e.component !== 'Prompt') return next(e)

      if (e.key === '!') {
        if ((await $.prompt.read()).text === '') isShell = true
        return next(e)
      }

      if (e.action === 'chat:submit') {
        isShell = false
        return next(e)
      }

      if (e.action === 'chat:cancel') {
        if ((await $.prompt.read()).text === '') isShell = false
        return next(e)
      }

      if (e.key !== 'tab' || e.action || !isShell) return next(e)

      const box = await $.prompt.read()
      pending = complete($, box).catch(() => undefined)
      return {}
    },
  }
}
