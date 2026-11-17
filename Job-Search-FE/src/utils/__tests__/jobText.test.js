import { describe, expect, it } from 'vitest'
import { cleanDescription, shorten } from '../jobText'

describe('cleanDescription', () => {
  it('returns an empty string for missing text', () => {
    expect(cleanDescription(undefined)).toBe('')
    expect(cleanDescription(null)).toBe('')
  })

  it('removes bold markers and heading hashes', () => {
    expect(cleanDescription('## About\n**Great** job')).toBe('About\nGreat job')
  })

  it('turns markdown bullets into • bullets', () => {
    expect(cleanDescription('* one\n- two')).toBe('• one\n• two')
  })

  it('unescapes markdown escapes and drops underline rules', () => {
    expect(cleanDescription('Pay\\: 5\\-10\nTitle\n-----')).toBe('Pay\\: 5-10\nTitle')
  })

  it('collapses runs of blank lines', () => {
    expect(cleanDescription('a\n\n\n\nb')).toBe('a\n\nb')
  })
})

describe('shorten', () => {
  it('leaves short text alone', () => {
    expect(shorten('short', 10)).toBe('short')
  })

  it('cuts on a whole word and adds an ellipsis', () => {
    expect(shorten('hello wonderful world', 15)).toBe('hello…')
  })

  it('cuts mid-word when there is no space to cut at', () => {
    expect(shorten('abcdefghij', 5)).toBe('abcde…')
  })
})
