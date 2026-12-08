import type { Register } from 'claude-code'
import { createShellComplete, type Deps } from './shell-mode.ts'

const KEYS = ['!', 'tab', 'return', 'escape']

export const register: Register = on => {
  const shell = createShellComplete()

  on('prompt.autocomplete', (_, e, next) => {
    shell.leaveShell()
    return next(e)
  })

  for (const key of KEYS) {
    on('ui.key', { component: 'Prompt', key }, ($, e, next) => {
      const deps: Deps = {
        plugin: { root: $.plugin.root },
        prompt: { read: () => $.prompt.read(), fill: input => $.prompt.fill(input) },
        process: { run: (argv, init) => $.process.run(argv, init) },
        ui: { status: text => $.ui.status(text) },
      }
      return shell.key(deps, e, next)
    }).catch(($, e, next) => next(e))
  }
}
