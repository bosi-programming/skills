import { describe, expect, test } from 'claude-code/testing'
import { applyCandidates, commonPrefix, wordAt } from '../hooks/completion.ts'

describe('wordAt', () => {
  test('takes the word that ends at the cursor', async () => {
    expect(wordAt('git chec', 8)).toEqual({ word: 'chec', start: 4 })
  })

  test('is empty after a space', async () => {
    expect(wordAt('git ', 4)).toEqual({ word: '', start: 4 })
  })

  test('ignores text after the cursor', async () => {
    expect(wordAt('git chec --x', 8)).toEqual({ word: 'chec', start: 4 })
  })
})

describe('commonPrefix', () => {
  test('is the start every candidate shares', async () => {
    expect(commonPrefix(['checkout', 'cherry', 'cherry-pick'])).toBe('che')
  })

  test('is the candidate itself when there is one', async () => {
    expect(commonPrefix(['checkout'])).toBe('checkout')
  })

  test('is empty with no candidates', async () => {
    expect(commonPrefix([])).toBe('')
  })
})

describe('applyCandidates', () => {
  test('one candidate replaces the word and adds a space', async () => {
    expect(applyCandidates({ text: 'git chec', cursor: 8 }, ['checkout'])).toEqual({
      text: 'git checkout ',
      cursor: 13,
      options: [],
      insert: 'kout ',
    })
  })

  test('one directory candidate adds no space', async () => {
    expect(applyCandidates({ text: 'ls ~/de', cursor: 7 }, ['~/dev/'])).toEqual({
      text: 'ls ~/dev/',
      cursor: 9,
      options: [],
      insert: 'v/',
    })
  })

  test('several candidates extend the word to their common prefix and list them', async () => {
    expect(applyCandidates({ text: 'git ch', cursor: 6 }, ['checkout', 'cherry', 'cherry-pick'])).toEqual({
      text: 'git che',
      cursor: 7,
      options: ['checkout', 'cherry', 'cherry-pick'],
      insert: 'e',
    })
  })

  test('keeps the text after the cursor', async () => {
    expect(applyCandidates({ text: 'git chec main', cursor: 8 }, ['checkout'])).toEqual({
      text: 'git checkout  main',
      cursor: 13,
      options: [],
      insert: 'kout ',
    })
  })

  test('drops duplicate candidates', async () => {
    expect(applyCandidates({ text: 'git chec', cursor: 8 }, ['checkout', 'checkout'])).toEqual({
      text: 'git checkout ',
      cursor: 13,
      options: [],
      insert: 'kout ',
    })
  })

  test('a candidate that does not extend the word has nothing to insert', async () => {
    expect(applyCandidates({ text: 'cat ~/x', cursor: 7 }, ['/Users/me/x1'])).toEqual({
      text: 'cat /Users/me/x1 ',
      cursor: 17,
      options: [],
      insert: undefined,
    })
  })

  test('no candidates gives nothing', async () => {
    expect(applyCandidates({ text: 'git zz', cursor: 6 }, [])).toBeUndefined()
  })
})
