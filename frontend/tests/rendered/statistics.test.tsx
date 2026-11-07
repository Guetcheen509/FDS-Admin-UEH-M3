import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import { StatisticsPage } from '../../src/pages/statistics'

const json = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status })
const STATS = {
  total: 5,
  by_status: { soumise: 1, recue: 1, en_traitement: 0, prete: 0, remise: 2, rejetee: 0, annulee: 0, expiree: 1 },
  average_days_to_ready: 3,
  late: 2,
  ratings: 2,
  satisfied_percent: 50,
}

beforeEach(() => localStorage.setItem('fds-admin.token', 'jeton-de-test'))
afterEach(() => {
  vi.unstubAllGlobals()
  localStorage.clear()
})

it('montre les statistiques et envoie la période au serveur (US-025)', async () => {
  const fetchMock = vi.fn(async (url: string) => {
    if (url.endsWith('/auth/me')) return json({ id: 9, first_name: 'Rose', last_name: 'Test', email: 'r@exemple.com', student_number: null, role: 'responsable' })
    if (url.endsWith('/document-types')) return json([{ id: 1, label: 'Relevé de notes', delay_days: 8, requires_study_year: true }])
    return json(STATS)
  })
  vi.stubGlobal('fetch', fetchMock)
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  render(
    <QueryClientProvider client={client}>
      <MemoryRouter>
        <StatisticsPage />
      </MemoryRouter>
    </QueryClientProvider>,
  )
  expect(await screen.findByText('50 %')).toBeInTheDocument()
  expect(screen.getByText('Étudiants satisfaits (2 évaluations)')).toBeInTheDocument()
  expect(screen.getByLabelText('Remise : 2')).toBeInTheDocument()
  await userEvent.selectOptions(await screen.findByLabelText('Type de document'), '1')
  const last = fetchMock.mock.calls.map(([url]) => url).filter((u) => u.includes('/statistics')).pop()
  expect(last).toBe('http://localhost:8000/api/v1/statistics?type=1')
  expect(screen.getByRole('button', { name: 'Télécharger le rapport (CSV)' })).toBeInTheDocument()
})
