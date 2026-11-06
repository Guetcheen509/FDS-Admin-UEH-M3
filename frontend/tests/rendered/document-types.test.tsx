import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import { DocumentTypesPage } from '../../src/pages/document-types'

const TYPES = [
  { id: 1, label: 'Relevé de notes', delay_days: 8, requires_study_year: true, active: true },
  { id: 3, label: 'Certificat MPC-II', delay_days: 8, requires_study_year: false, active: false },
]
const json = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status })

function stubApi(handler: (url: string, init?: RequestInit) => Response) {
  const fetchMock = vi.fn(async (url: string, init?: RequestInit) =>
    url.endsWith('/auth/me')
      ? json({ id: 9, first_name: 'Rose', last_name: 'Test', email: 'r@exemple.com', student_number: null, role: 'responsable' })
      : handler(url, init),
  )
  vi.stubGlobal('fetch', fetchMock)
  return fetchMock
}

function renderPage() {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  return render(
    <QueryClientProvider client={client}>
      <MemoryRouter>
        <DocumentTypesPage />
      </MemoryRouter>
    </QueryClientProvider>,
  )
}

beforeEach(() => localStorage.setItem('fds-admin.token', 'jeton-de-test'))
afterEach(() => {
  vi.unstubAllGlobals()
  localStorage.clear()
})

describe('types de documents (US-016)', () => {
  it('liste les types, actifs ou non, et ajoute un type', async () => {
    const fetchMock = stubApi((_url, init) =>
      init?.method === 'POST' ? json({ id: 4, label: 'Diplôme', delay_days: 15, requires_study_year: false, active: true }, 201) : json(TYPES),
    )
    renderPage()
    expect(await screen.findByDisplayValue('Relevé de notes')).toBeInTheDocument()
    expect(screen.getByText('Désactivé')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Réactiver' })).toBeInTheDocument()
    await userEvent.type(screen.getByLabelText('Libellé'), 'Diplôme')
    const delay = screen.getByLabelText('Délai (jours)')
    await userEvent.clear(delay)
    await userEvent.type(delay, '15')
    await userEvent.click(screen.getByRole('button', { name: 'Ajouter' }))
    const post = fetchMock.mock.calls.find(([, init]) => init?.method === 'POST')
    expect(post?.[0]).toBe('http://localhost:8000/api/v1/admin/document-types')
    expect(JSON.parse(String(post?.[1]?.body))).toEqual({ label: 'Diplôme', delay_days: 15, requires_study_year: false })
  })

  it("désactive un type et affiche le refus de l'API", async () => {
    const fetchMock = stubApi((_url, init) =>
      init?.method === 'PATCH' ? json({ detail: 'Un type de document porte déjà ce libellé.' }, 409) : json(TYPES),
    )
    renderPage()
    await userEvent.click(await screen.findByRole('button', { name: 'Désactiver' }))
    const patch = fetchMock.mock.calls.find(([, init]) => init?.method === 'PATCH')
    expect(patch?.[0]).toBe('http://localhost:8000/api/v1/admin/document-types/1')
    expect(JSON.parse(String(patch?.[1]?.body))).toEqual({ active: false })
    expect(await screen.findByRole('alert')).toHaveTextContent('porte déjà ce libellé')
  })
})
