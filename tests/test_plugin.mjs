import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import { dirname, resolve } from 'node:path'
import test from 'node:test'
import { fileURLToPath } from 'node:url'

import * as plugin from '../index.js'

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..')

test('package declares a DSH bundle and its local resources exist', async () => {
  const pkg = JSON.parse(await readFile(resolve(ROOT, 'package.json'), 'utf8'))

  assert.equal(pkg.name, 'dsh-skill-game-ui-image-text-redraw')
  assert.equal(pkg.dsh?.bundle?.patch, './cordis.patch.yml')
  assert.equal(pkg.engines?.dsh, '^0.3.0-rc.5')
  assert.match(await readFile(resolve(ROOT, pkg.dsh.bundle.patch), 'utf8'), /dsh-skill-game-ui-image-text-redraw/)
  assert.ok((await readFile(resolve(ROOT, pkg.icon))).length > 0)

  for (const language of ['en', 'zh']) {
    const locale = JSON.parse(await readFile(resolve(ROOT, `locale/${language}.json`), 'utf8'))
    assert.ok(locale.meta.title)
    assert.ok(locale.meta.description)
  }
})

test('plugin registers one invocable skill and loads its body without frontmatter', async () => {
  let factory
  const ctx = {
    skills: {
      registerProvider(create) {
        factory = create
        return () => {}
      },
    },
  }

  plugin.apply(ctx)
  assert.equal(typeof factory, 'function')

  const provider = factory({ signal: new AbortController().signal, invalidate() {} })
  assert.equal(provider.name, 'game-ui-image-text-redraw')

  const candidates = await provider.list({})
  assert.equal(candidates.length, 1)

  const candidate = candidates[0]
  assert.equal(candidate.name, 'game-ui-image-text-redraw')
  assert.deepEqual(candidate.invocation, { modelInvocable: true, userInvocable: true })
  assert.equal(candidate.resourceBase.kind, 'directory')
  assert.equal(candidate.resourceBase.path, ROOT)
  assert.ok(candidate.description.startsWith('汉化游戏界面时重绘'))

  const loaded = await provider.get(candidate, {})
  assert.equal(loaded.name, candidate.name)
  assert.equal(loaded.description, candidate.description)
  assert.match(loaded.content, /^# 游戏 UI 贴图文字重绘/)
  assert.doesNotMatch(loaded.content, /^---/)
})
