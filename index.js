/**
 * DSH Host plugin that exposes the repository's SKILL.md as a session skill.
 *
 * The provider reads SKILL.md on demand, so the packaged skill stays the single
 * source of truth for its name, description and instructions. No DSH package
 * imports or runtime dependencies are needed.
 */

import { readFile } from 'node:fs/promises'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

export const name = 'game-ui-image-text-redraw'
export const inject = ['skills']

const ROOT = dirname(fileURLToPath(import.meta.url))
const SKILL_PATH = join(ROOT, 'SKILL.md')
const PROVIDER_NAME = 'game-ui-image-text-redraw'
const RESOURCE_BASE = Object.freeze({ kind: 'directory', path: ROOT })
const INVOCATION = Object.freeze({ modelInvocable: true, userInvocable: true })

/** Read the small YAML frontmatter used by this repository's SKILL.md. */
function parseSkill(raw) {
  const text = raw.replace(/^\uFEFF/, '').replace(/\r\n/g, '\n')
  const match = /^---\n([\s\S]*?)\n---\n?/.exec(text)
  if (!match) throw new Error('SKILL.md is missing YAML frontmatter')

  const fields = Object.create(null)
  for (const line of match[1].split('\n')) {
    const entry = /^([A-Za-z0-9_-]+):\s*(.*?)\s*$/.exec(line)
    if (entry) fields[entry[1]] = entry[2].replace(/^(['"])(.*)\1$/, '$2')
  }
  if (!fields.name || !fields.description) {
    throw new Error('SKILL.md frontmatter requires name and description')
  }
  return {
    name: fields.name,
    description: fields.description,
    content: text.slice(match[0].length).trim(),
  }
}

async function loadSkill() {
  return parseSkill(await readFile(SKILL_PATH, 'utf8'))
}

const provider = {
  name: PROVIDER_NAME,
  async list() {
    const skill = await loadSkill()
    return [{
      name: skill.name,
      description: skill.description,
      invocation: INVOCATION,
      provider: PROVIDER_NAME,
      source: 'custom',
      resourceBase: RESOURCE_BASE,
      // Let an explicit user-level or project-level skill of the same name win.
      rank: 600,
      locator: SKILL_PATH,
    }]
  },
  async get() {
    const skill = await loadSkill()
    return {
      name: skill.name,
      description: skill.description,
      invocation: INVOCATION,
      provider: PROVIDER_NAME,
      source: 'custom',
      resourceBase: RESOURCE_BASE,
      content: skill.content,
    }
  },
}

/** Register the package-provided skill with DSH's layered skills registry. */
export function apply(ctx) {
  ctx.skills.registerProvider(() => provider)
}
