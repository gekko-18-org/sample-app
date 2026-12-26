import assert from 'node:assert/strict'
import test from 'node:test'
import isOdd from 'is-odd'

test('mise.toml の Node.js で動く', () => assert.match(process.version, /^v24\./))
test('奇数を見分ける', () => assert.equal(isOdd(3), true))
