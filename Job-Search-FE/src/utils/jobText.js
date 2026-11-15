// Job descriptions from the job boards arrive as markdown. These helpers turn
// them into plain text that is comfortable to read in a short preview.

const SHORT_PREVIEW_LENGTH = 1200

/** Remove markdown symbols (bold, heading underlines, escapes) and tidy bullets. */
export function cleanDescription(markdown) {
  return (markdown || '')
    .replace(/\r/g, '')
    .replace(/\\([\\`*_{}[\]()#+\-.!|>~])/g, '$1') // "\-" -> "-"
    .replace(/^[-=]{3,}\s*$/gm, '') // lines like "--------" under headings
    .replace(/\*\*|__/g, '') // bold
    .replace(/^[ \t]*[*-][ \t]+/gm, '• ') // bullets
    .replace(/^#{1,6}\s+/gm, '') // "## Heading"
    .replace(/\n{3,}/g, '\n\n')
    .trim()
}

/** Cut text to about `maxLength` characters, ending on a whole word. */
export function shorten(text, maxLength = SHORT_PREVIEW_LENGTH) {
  if (text.length <= maxLength) return text
  const cut = text.slice(0, maxLength)
  const lastSpace = cut.lastIndexOf(' ')
  return `${cut.slice(0, lastSpace > 0 ? lastSpace : maxLength).trimEnd()}…`
}
