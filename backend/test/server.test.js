import test from 'node:test'
import assert from 'node:assert/strict'
import request from 'supertest'
import app from '../src/server.js'

test('POST /api/assessment validates required payload', async () => {
  const response = await request(app).post('/api/assessment').send({ utterance: '' })

  assert.equal(response.status, 400)
  assert.match(response.body.error, /required/i)
})

test('POST /api/notify-parent returns queued mock payload', async () => {
  const response = await request(app).post('/api/notify-parent').send({
    channel: 'sms',
    parentContact: '+254700123456',
    message: 'Assessment complete',
  })

  assert.equal(response.status, 200)
  assert.equal(response.body.queued, true)
  assert.equal(response.body.provider, 'mock-notifier')
})
