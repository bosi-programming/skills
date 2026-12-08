import { expect, test } from 'claude-code/testing'
import { createShellComplete, type Deps } from '../hooks/shell-mode.ts'

const PROMPT = { component: 'Prompt', requestId: 'site:prompt' } as const

const fake = (box: { text: string; cursor: number }, stdout: string) => {
  const ran: (readonly string[])[] = []
  const filled: { text: string; cursor?: number; mode?: string }[] = []
  const statuses: (string | undefined)[] = []
  const passed: string[] = []
  const $: Deps = {
    plugin: { root: '/mod' },
    prompt: {
      read: async () => box,
      fill: async e => {
        filled.push({ text: e.text, cursor: e.cursor, mode: e.mode })
        return { isFilled: true, text: e.text, cursor: e.cursor ?? e.text.length }
      },
    },
    process: {
      run: async argv => {
        ran.push(argv)
        const isProbe = argv[0] === 'test'
        return { exitCode: 0, stdout: isProbe ? '' : stdout, stderr: '', isStdoutTruncated: false, isStderrTruncated: false }
      },
    },
    ui: { status: text => void statuses.push(text) },
  }
  const next = async (e: { key?: string; text?: string }) => {
    passed.push(e.key ?? e.text ?? '')
    return {}
  }
  const completions = () => ran.filter(argv => argv[0] !== 'test')
  return { $, next, filled, statuses, passed, completions }
}

test('Tab in shell mode completes the word from bash', async () => {
  const shell = createShellComplete()
  const f = fake({ text: 'git chec', cursor: 8 }, 'checkout\n')
  f.$.prompt.read = async () => ({ text: '', cursor: 0 })
  await shell.key(f.$, { ...PROMPT, key: '!' }, f.next)
  f.$.prompt.read = async () => ({ text: 'git chec', cursor: 8 })

  await shell.key(f.$, { ...PROMPT, key: 'tab' }, f.next)
  await shell.settled()

  expect(f.completions().at(-1)).toEqual([expect.any(String), '/mod/scripts/complete.bash', 'git chec'])
  expect(f.filled).toEqual([{ text: 'kout ', cursor: undefined, mode: 'insert' }])
  expect(f.passed).toEqual(['!'])
})

test('Tab in shell mode lists several candidates on the status line', async () => {
  const shell = createShellComplete()
  const f = fake({ text: '', cursor: 0 }, 'checkout\ncherry\ncherry-pick\n')
  await shell.key(f.$, { ...PROMPT, key: '!' }, f.next)
  f.$.prompt.read = async () => ({ text: 'git ch', cursor: 6 })

  await shell.key(f.$, { ...PROMPT, key: 'tab' }, f.next)
  await shell.settled()

  expect(f.filled).toEqual([{ text: 'e', cursor: undefined, mode: 'insert' }])
  expect(f.statuses.at(-1)).toBe('checkout  cherry  cherry-pick')
})

test('Tab in the normal prompt runs nothing', async () => {
  const shell = createShellComplete()
  const f = fake({ text: 'hello', cursor: 5 }, 'x\n')

  await shell.key(f.$, { ...PROMPT, key: 'tab' }, f.next)
  await shell.settled()

  expect(f.completions()).toEqual([])
  expect(f.passed).toEqual(['tab'])
})

test('typing in the normal prompt leaves shell mode', async () => {
  const shell = createShellComplete()
  const f = fake({ text: '', cursor: 0 }, 'x\n')
  await shell.key(f.$, { ...PROMPT, key: '!' }, f.next)
  shell.leaveShell()
  f.$.prompt.read = async () => ({ text: 'h', cursor: 1 })

  await shell.key(f.$, { ...PROMPT, key: 'tab' }, f.next)
  await shell.settled()

  expect(f.completions()).toEqual([])
})

test('submitting leaves shell mode', async () => {
  const shell = createShellComplete()
  const f = fake({ text: '', cursor: 0 }, 'ls\n')
  await shell.key(f.$, { ...PROMPT, key: '!' }, f.next)
  f.$.prompt.read = async () => ({ text: 'ls', cursor: 2 })
  await shell.key(f.$, { ...PROMPT, key: 'return', action: 'chat:submit' }, f.next)

  await shell.key(f.$, { ...PROMPT, key: 'tab' }, f.next)
  await shell.settled()

  expect(f.completions()).toEqual([])
})

test('Escape on an empty shell prompt leaves shell mode', async () => {
  const shell = createShellComplete()
  const f = fake({ text: '', cursor: 0 }, 'ls\n')
  await shell.key(f.$, { ...PROMPT, key: '!' }, f.next)
  await shell.key(f.$, { ...PROMPT, key: 'escape', action: 'chat:cancel' }, f.next)
  f.$.prompt.read = async () => ({ text: 'l', cursor: 1 })

  await shell.key(f.$, { ...PROMPT, key: 'tab' }, f.next)
  await shell.settled()

  expect(f.completions()).toEqual([])
})

test('a Tab the engine already handles is left alone', async () => {
  const shell = createShellComplete()
  const f = fake({ text: '', cursor: 0 }, 'git\n')
  await shell.key(f.$, { ...PROMPT, key: '!' }, f.next)
  f.$.prompt.read = async () => ({ text: 'git', cursor: 3 })

  await shell.key(f.$, { ...PROMPT, key: 'tab', action: 'autocomplete:accept' }, f.next)

  expect(f.completions()).toEqual([])
  expect(f.passed).toEqual(['!', 'tab'])
})

test('a ! typed into a draft does not enter shell mode', async () => {
  const shell = createShellComplete()
  const f = fake({ text: 'hi', cursor: 2 }, 'x\n')
  await shell.key(f.$, { ...PROMPT, key: '!' }, f.next)

  await shell.key(f.$, { ...PROMPT, key: 'tab' }, f.next)
  await shell.settled()

  expect(f.completions()).toEqual([])
})

test('Tab with no candidates changes nothing', async () => {
  const shell = createShellComplete()
  const f = fake({ text: '', cursor: 0 }, '')
  await shell.key(f.$, { ...PROMPT, key: '!' }, f.next)
  f.$.prompt.read = async () => ({ text: 'zz', cursor: 2 })

  await shell.key(f.$, { ...PROMPT, key: 'tab' }, f.next)
  await shell.settled()

  expect(f.filled).toEqual([])
  expect(f.passed).toEqual(['!'])
})

test('Tab is answered before bash finishes', async () => {
  const shell = createShellComplete()
  const f = fake({ text: '', cursor: 0 }, '')
  await shell.key(f.$, { ...PROMPT, key: '!' }, f.next)
  f.$.prompt.read = async () => ({ text: 'git chec', cursor: 8 })
  let finish: (stdout: string) => void = () => {}
  let markStarted: () => void = () => {}
  const started = new Promise<void>(resolve => (markStarted = resolve))
  const run = f.$.process.run
  f.$.process.run = argv =>
    argv[0] === 'test'
      ? run(argv)
      : new Promise(resolve => {
          finish = stdout =>
            resolve({ exitCode: 0, stdout, stderr: '', isStdoutTruncated: false, isStderrTruncated: false })
          markStarted()
        })

  const answer = await shell.key(f.$, { ...PROMPT, key: 'tab' }, f.next)

  expect(answer).toEqual({})
  expect(f.filled).toEqual([])
  await started
  finish('checkout\n')
  await shell.settled()
  expect(f.filled).toEqual([{ text: 'kout ', cursor: undefined, mode: 'insert' }])
})

test('typing while bash runs drops the completion', async () => {
  const shell = createShellComplete()
  const f = fake({ text: '', cursor: 0 }, 'checkout\n')
  await shell.key(f.$, { ...PROMPT, key: '!' }, f.next)
  const boxes = [
    { text: 'git chec', cursor: 8 },
    { text: 'git check', cursor: 9 },
  ]
  f.$.prompt.read = async () => boxes.shift() ?? { text: 'git check', cursor: 9 }

  await shell.key(f.$, { ...PROMPT, key: 'tab' }, f.next)
  await shell.settled()

  expect(f.filled).toEqual([])
})

test('a completion that rewrites the word keeps shell mode with a leading !', async () => {
  const shell = createShellComplete()
  const f = fake({ text: '', cursor: 0 }, '/Users/me/x1\n')
  await shell.key(f.$, { ...PROMPT, key: '!' }, f.next)
  f.$.prompt.read = async () => ({ text: 'cat ~/x', cursor: 7 })

  await shell.key(f.$, { ...PROMPT, key: 'tab' }, f.next)
  await shell.settled()

  expect(f.filled).toEqual([{ text: '!cat /Users/me/x1 ', cursor: 18, mode: 'replace' }])
})
