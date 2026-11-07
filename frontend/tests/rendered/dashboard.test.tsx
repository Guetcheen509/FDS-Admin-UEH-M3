import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { homePathForRole } from '../../src/entities/session'
import { DashboardPage } from '../../src/pages/dashboard'

const json = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status })
const ITEM = {
  id: 4,
  ticket: 'FDS-PA-20261101-001',
  student_name: 'Paul Test',
  document_type: 'Attestation',
  status: 'recue',
  submitted_at: '2026-11-01T15:00:00Z',
  expected_expiry_at: '2026-11-09T15:00:00Z',
}

function renderWith(board: unknown) {
  vi.stubGlobal(
    'fetch',
    vi.fn(async (url: string) =>
      url.endsWith('/auth/me')
        ? json({ id: 9, first_name: 'Rose', last_name: 'Test', email: 'r@exemple.com', student_number: null, role: 'responsable' })
        : json(board),
    ),
  )
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  return render(
    <QueryClientProvider client={client}>
      <MemoryRouter>
        <DashboardPage />
      </MemoryRouter>
    </QueryClientProvider>,
  )
}

beforeEach(() => localStorage.setItem('fds-admin.token', 'jeton-de-test'))
afterEach(() => {
  vi.unstubAllGlobals()
  localStorage.clear()
})

describe('tableau de bord (US-020)', () => {
  it('montre les chiffres, la répartition et les demandes bloquées', async () => {
    renderWith({
      total: 5,
      by_status: { soumise: 2, recue: 1, en_traitement: 0, prete: 1, remise: 1, rejetee: 0, annulee: 0, expiree: 0 },
      last_7_days: 2,
      last_30_days: 4,
      average_days_to_ready: 5,
      blocked: [ITEM],
      to_take: [],
    })
    expect(await screen.findByText('Demandes au total')).toBeInTheDocument()
    expect(screen.getByText('5 j')).toBeInTheDocument()
    expect(screen.getByLabelText('Soumise : 2')).toBeInTheDocument()
    expect(screen.getByText('Demandes bloquées (1)')).toBeInTheDocument()
    expect(screen.getByText('FDS-PA-20261101-001')).toBeInTheDocument()
    expect(screen.getByText("Aucune demande sur le point d'expirer.")).toBeInTheDocument()
  })

  it('reste lisible quand le service est vide', async () => {
    renderWith({
      total: 0,
      by_status: {},
      last_7_days: 0,
      last_30_days: 0,
      average_days_to_ready: null,
      blocked: [],
      to_take: [],
    })
    expect(await screen.findByText('Aucune demande bloquée.')).toBeInTheDocument()
    expect(screen.getByText('—')).toBeInTheDocument()
  })

  it('le responsable arrive sur le tableau de bord', () => {
    expect(homePathForRole('responsable')).toBe('/tableau-de-bord')
    expect(homePathForRole('agent')).toBe('/agent')
  })
})
