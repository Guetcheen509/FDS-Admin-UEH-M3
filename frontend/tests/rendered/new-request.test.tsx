import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import { NewRequestPage } from '../../src/pages/new-request'

const TYPES = [
  { id: 1, label: 'Relevé de notes', delay_days: 8, requires_study_year: true },
  { id: 2, label: 'Attestation', delay_days: 8, requires_study_year: false },
]
const YEARS = ['MPC-I', 'MPC-II']

function mockApi(onPost: () => Response) {
  const fetchMock = vi.fn(async (url: string, init?: RequestInit) => {
    if (url.endsWith('/document-types')) return new Response(JSON.stringify(TYPES))
    if (url.endsWith('/study-years')) return new Response(JSON.stringify(YEARS))
    void init
    return onPost()
  })
  vi.stubGlobal('fetch', fetchMock)
  return fetchMock
}

function renderPage() {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  return render(
    <QueryClientProvider client={client}>
      <MemoryRouter>
        <NewRequestPage />
      </MemoryRouter>
    </QueryClientProvider>,
  )
}

afterEach(() => vi.unstubAllGlobals())

describe('page Nouvelle demande', () => {
  it("n'affiche l'année que pour un relevé de notes, avec le délai", async () => {
    mockApi(() => new Response('{}', { status: 500 }))
    renderPage()
    await screen.findByRole('option', { name: 'Attestation' })
    const type = screen.getByLabelText('Type de document')
    await userEvent.selectOptions(type, 'Attestation')
    expect(screen.queryByLabelText("Année d'études")).not.toBeInTheDocument()
    expect(screen.getByText('Délai standard indiqué : 8 jours')).toBeInTheDocument()
    await userEvent.selectOptions(type, 'Relevé de notes')
    expect(screen.getByLabelText("Année d'études")).toBeInTheDocument()
  })

  it('soumet un relevé et affiche le ticket', async () => {
    const fetchMock = mockApi(
      () =>
        new Response(
          JSON.stringify({
            id: 1,
            ticket: 'FDS-ET-20261105-001',
            status: 'soumise',
            study_year: 'MPC-II',
            submitted_at: '2026-11-05T17:00:00Z',
          }),
          { status: 201 },
        ),
    )
    renderPage()
    await screen.findByRole('option', { name: 'Relevé de notes' })
    await userEvent.selectOptions(screen.getByLabelText('Type de document'), 'Relevé de notes')
    await screen.findByRole('option', { name: 'MPC-II' })
    await userEvent.selectOptions(screen.getByLabelText("Année d'études"), 'MPC-II')
    await userEvent.upload(screen.getByLabelText("Carte d'étudiant (obligatoire)"), new File(['%PDF-1.4'], 'carte.pdf', { type: 'application/pdf' }))
    expect(screen.getByText('carte.pdf')).toBeInTheDocument()
    await userEvent.click(screen.getByRole('button', { name: 'Soumettre la demande' }))
    expect(await screen.findByText('✓ Demande enregistrée avec succès')).toBeInTheDocument()
    expect(screen.getByText('FDS-ET-20261105-001')).toBeInTheDocument()
    const post = fetchMock.mock.calls.find((call) => call[1]?.method === 'POST')
    const form = post?.[1]?.body as FormData
    expect(form.get('document_type_id')).toBe('1')
    expect((form.get('card') as File).name).toBe('carte.pdf')
  })

  it("affiche le refus de l'API à côté du formulaire", async () => {
    mockApi(
      () => new Response(JSON.stringify({ detail: "Précisez l'année d'études concernée par ce document." }), { status: 422 }),
    )
    renderPage()
    await screen.findByRole('option', { name: 'Relevé de notes' })
    await userEvent.selectOptions(screen.getByLabelText('Type de document'), 'Relevé de notes')
    await userEvent.upload(screen.getByLabelText("Carte d'étudiant (obligatoire)"), new File(['%PDF-1.4'], 'carte.pdf', { type: 'application/pdf' }))
    await userEvent.click(screen.getByRole('button', { name: 'Soumettre la demande' }))
    expect(await screen.findByRole('alert')).toHaveTextContent("Précisez l'année d'études concernée par ce document.")
  })

  it("désactive l'envoi tant qu'aucun type n'est choisi", async () => {
    mockApi(() => new Response('{}'))
    renderPage()
    await screen.findByRole('option', { name: 'Attestation' })
    expect(screen.getByRole('button', { name: 'Soumettre la demande' })).toBeDisabled()
  })

  it("refuse un fichier de plus de 4 Mo sans l'envoyer", async () => {
    mockApi(() => new Response('{}'))
    renderPage()
    await screen.findByRole('option', { name: 'Attestation' })
    const big = new File([new Uint8Array(4 * 1024 * 1024 + 1)], 'carte.pdf', { type: 'application/pdf' })
    await userEvent.upload(screen.getByLabelText("Carte d'étudiant (obligatoire)"), big)
    expect(screen.getByRole('alert')).toHaveTextContent('dépasse 4 Mo')
    expect(screen.getByRole('button', { name: 'Soumettre la demande' })).toBeDisabled()
  })
})
