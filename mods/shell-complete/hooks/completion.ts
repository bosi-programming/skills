export type Box = { text: string; cursor: number }

export type Completed = { text: string; cursor: number; options: string[]; insert: string | undefined }

export const wordAt = (text: string, cursor: number): { word: string; start: number } => {
  const before = text.slice(0, cursor)
  const start = before.search(/\S*$/)
  return { word: before.slice(start), start }
}

export const commonPrefix = (candidates: readonly string[]): string => {
  if (candidates.length === 0) return ''
  return candidates.reduce((prefix, candidate) => {
    let i = 0
    while (i < prefix.length && i < candidate.length && prefix[i] === candidate[i]) i++
    return prefix.slice(0, i)
  })
}

export const applyCandidates = (box: Box, candidates: readonly string[]): Completed | undefined => {
  const unique = [...new Set(candidates)]
  if (unique.length === 0) return undefined
  const { word, start } = wordAt(box.text, box.cursor)
  const isSingle = unique.length === 1
  const prefix = commonPrefix(unique)
  const replacement = prefix.length >= word.length ? prefix : word
  const suffix = isSingle && !replacement.endsWith('/') ? ' ' : ''
  const head = box.text.slice(0, start) + replacement + suffix
  return {
    text: head + box.text.slice(box.cursor),
    cursor: head.length,
    options: isSingle ? [] : unique,
    insert: replacement.startsWith(word) ? replacement.slice(word.length) + suffix : undefined,
  }
}
