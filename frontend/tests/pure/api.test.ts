import { getApiHealth, toApiHealth } from '../../src/shared/api'
import { joinUrl } from '../../src/shared/lib'

describe('joinUrl', () => {
  it.each([
    ['http://api', '/health', 'http://api/health'],
    ['http://api/', 'health', 'http://api/health'],
    ['http://api//', '//health', 'http://api/health'],
  ])('joint %s et %s', (base, path, expected) => {
    expect(joinUrl(base, path)).toBe(expected)
  })
})

describe('santé de l\'API', () => {
  it('traduit le DTO serveur en type du frontend', () => {
    expect(toApiHealth({ status: 'ok' })).toEqual({ available: true })
    expect(toApiHealth({ status: 'ko' })).toEqual({ available: false })
  })

  it('appelle /api/v1/health', async () => {
    const fetchImpl = vi.fn(async () => new Response(JSON.stringify({ status: 'ok' }), { status: 200 }))
    await expect(getApiHealth(fetchImpl)).resolves.toEqual({ available: true })
    expect(fetchImpl).toHaveBeenCalledWith('http://localhost:8000/api/v1/health')
  })

  it('échoue sur une réponse HTTP en erreur', async () => {
    const fetchImpl = vi.fn(async () => new Response('', { status: 503 }))
    await expect(getApiHealth(fetchImpl)).rejects.toThrow("Le service n'a pas pu traiter la demande")
  })
})
