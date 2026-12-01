import { beforeEach, describe, expect, it, vi } from 'vitest'

import { getToken, request, setToken, streamPost } from '@/api/client'

function jsonResponse(body: unknown, status = 200, statusText = ''): Response {
  return {
    ok: status >= 200 && status < 300,
    status,
    statusText,
    json: async () => body,
  } as Response
}

function sseResponse(text: string): Response {
  const encoder = new TextEncoder()
  let sent = false
  return {
    ok: true,
    status: 200,
    body: {
      getReader() {
        return {
          async read() {
            if (sent) return { done: true, value: undefined }
            sent = true
            return { done: false, value: encoder.encode(text) }
          },
        }
      },
    },
  } as unknown as Response
}

describe('api client', () => {
  beforeEach(() => {
    localStorage.clear()
    vi.restoreAllMocks()
  })

  it('stores and reads the auth token', () => {
    expect(getToken()).toBeNull()
    setToken('abc')
    expect(getToken()).toBe('abc')
    setToken(null)
    expect(getToken()).toBeNull()
  })

  it('request attaches auth header and parses JSON', async () => {
    setToken('tok')
    const fetchMock = vi.fn().mockResolvedValue(jsonResponse({ hello: 'world' }))
    vi.stubGlobal('fetch', fetchMock)

    const result = await request<{ hello: string }>('/api/ping')
    expect(result).toEqual({ hello: 'world' })
    const init = fetchMock.mock.calls[0][1]
    expect(init.headers.get('Authorization')).toBe('Bearer tok')
  })

  it('request throws the server detail on error', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue(jsonResponse({ detail: '邮箱或密码错误' }, 401)),
    )
    await expect(request('/api/v1/auth/login')).rejects.toThrow('邮箱或密码错误')
  })

  it('streamPost decodes SSE delta frames and ignores done', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue(
        sseResponse(
          'data: {"delta":"你"}\n\ndata: {"delta":"好"}\n\ndata: {"done":true}\n\n',
        ),
      ),
    )
    const deltas: string[] = []
    await streamPost('/api/chat', { content: 'hi' }, (d) => deltas.push(d))
    expect(deltas.join('')).toBe('你好')
  })

  it('streamPost throws on an error frame', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue(sseResponse('data: {"error":"boom"}\n\n')),
    )
    await expect(streamPost('/api/chat', {}, () => {})).rejects.toThrow('boom')
  })
})
