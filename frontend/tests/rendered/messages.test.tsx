import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MessageThread } from '../../src/entities/request'

const json = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status })
const MINE = { id: 1, author_role: 'etudiant', mine: true, body: 'Où en est ma demande ?', created_at: '2026-11-07T12:00:00Z' }
const AGENT = { id: 2, author_role: 'agent', mine: false, body: 'En cours de traitement.', created_at: '2026-11-07T12:05:00Z' }

function renderThread(handler: (url: string, init?: RequestInit) => Response, viewer: 'etudiant' | 'agent' = 'etudiant') {
  const fetchMock = vi.fn(async (url: string, init?: RequestInit) => handler(url, init))
  vi.stubGlobal('fetch', fetchMock)
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  render(
    <QueryClientProvider client={client}>
      <MessageThread requestId={1} viewer={viewer} />
    </QueryClientProvider>,
  )
  return fetchMock
}

beforeEach(() => localStorage.setItem('fds-admin.token', 'jeton-de-test'))
afterEach(() => {
  vi.unstubAllGlobals()
  localStorage.clear()
})

describe('messages (US-023)', () => {
  it("l'étudiant envoie un message et le fil se met à jour", async () => {
    const fetchMock = renderThread((_url, init) =>
      init?.method === 'POST' ? json({ can_write: true, messages: [MINE, AGENT] }, 201) : json({ can_write: true, messages: [] }),
    )
    expect(await screen.findByText("Aucun message pour l'instant.")).toBeInTheDocument()
    const send = screen.getByRole('button', { name: 'Envoyer' })
    expect(send).toBeDisabled()
    await userEvent.type(screen.getByLabelText('Votre message'), 'Où en est ma demande ?')
    await userEvent.click(send)
    expect(await screen.findByText('En cours de traitement.')).toBeInTheDocument()
    expect(screen.getByText('Agent administratif', { exact: false })).toBeInTheDocument()
    const post = fetchMock.mock.calls.find(([, init]) => init?.method === 'POST')
    expect(post?.[0]).toBe('http://localhost:8000/api/v1/requests/1/messages')
    expect(JSON.parse(String(post?.[1]?.body))).toEqual({ body: 'Où en est ma demande ?' })
  })

  it('reste en lecture seule quand on ne peut pas écrire', async () => {
    renderThread(() => json({ can_write: false, messages: [MINE] }), 'agent')
    expect(await screen.findByText('Où en est ma demande ?')).toBeInTheDocument()
    expect(screen.getByText('Lecture seule.')).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Envoyer' })).not.toBeInTheDocument()
  })
})
