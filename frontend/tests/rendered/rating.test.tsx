import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { RatingPanel } from '../../src/entities/request'

const json = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status })

function renderPanel(handler: (url: string, init?: RequestInit) => Response) {
  const fetchMock = vi.fn(async (url: string, init?: RequestInit) => handler(url, init))
  vi.stubGlobal('fetch', fetchMock)
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  const view = render(
    <QueryClientProvider client={client}>
      <RatingPanel requestId={3} />
    </QueryClientProvider>,
  )
  return { fetchMock, view }
}

beforeEach(() => localStorage.setItem('fds-admin.token', 'jeton-de-test'))
afterEach(() => {
  vi.unstubAllGlobals()
  localStorage.clear()
})

describe('évaluation de satisfaction (US-024)', () => {
  it("l'étudiant choisit une note, commente et envoie", async () => {
    const { fetchMock } = renderPanel((_url, init) =>
      init?.method === 'POST'
        ? json({ rating: { score: 4, comment: 'Bien', created_at: '2026-11-07T12:00:00Z' }, can_rate: false }, 201)
        : json({ rating: null, can_rate: true }),
    )
    const send = await screen.findByRole('button', { name: 'Envoyer mon avis' })
    expect(send).toBeDisabled()
    await userEvent.click(screen.getByRole('radio', { name: '4 sur 5' }))
    await userEvent.type(screen.getByLabelText('Commentaire (facultatif)'), 'Bien')
    await userEvent.click(send)
    expect(await screen.findByText('« Bien »')).toBeInTheDocument()
    expect(screen.getByLabelText('4 sur 5')).toBeInTheDocument()
    const post = fetchMock.mock.calls.find(([, init]) => init?.method === 'POST')
    expect(JSON.parse(String(post?.[1]?.body))).toEqual({ score: 4, comment: 'Bien' })
  })

  it("ne montre rien quand on ne peut pas noter et qu'il n'y a pas de note", async () => {
    const { fetchMock, view } = renderPanel(() => json({ rating: null, can_rate: false }))
    await vi.waitFor(() => expect(fetchMock).toHaveBeenCalled())
    expect(view.container).toBeEmptyDOMElement()
  })
})
