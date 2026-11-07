import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import type { ReactNode } from 'react'
import { MemoryRouter } from 'react-router-dom'
import { AgentQueuePage } from '../../src/pages/agent-queue'
import { MyRequestsPage } from '../../src/pages/my-requests'

const SUMMARY = {
  id: 1,
  ticket: 'FDS-ET-20261105-001',
  student_name: 'Étudiant Démo',
  document_type: 'Relevé de notes',
  status: 'soumise',
  study_year: 'MPC-II',
  submitted_at: '2026-11-05T17:00:00Z',
  next_status: 'recue',
}
const HISTORY_SOUMISE = [{ old_status: null, new_status: 'soumise', changed_at: '2026-11-05T17:00:00Z', author_role: 'etudiant' }]

type Handler = (url: string, init?: RequestInit) => Response
/** Rôle de la session simulée ; `/auth/me` répond avec ce compte (US-009). */
let sessionRole = 'agent'

function stubApi(handler: Handler) {
  const fetchMock = vi.fn(async (url: string, init?: RequestInit) =>
    url.endsWith('/auth/me')
      ? json({ id: 9, first_name: 'Marie', last_name: 'Test', email: 'm@exemple.com', student_number: null, role: sessionRole })
      : url.endsWith('/messages') && !init?.method
        ? json({ messages: [], can_write: false })
        : handler(url, init),
  )
  vi.stubGlobal('fetch', fetchMock)
  return fetchMock
}
const json = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status })

function renderWith(page: ReactNode) {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  return render(
    <QueryClientProvider client={client}>
      <MemoryRouter>{page}</MemoryRouter>
    </QueryClientProvider>,
  )
}

beforeEach(() => {
  sessionRole = 'agent'
  localStorage.setItem('fds-admin.token', 'jeton-de-test')
})
afterEach(() => {
  vi.unstubAllGlobals()
  localStorage.clear()
})

describe("file de l'agent", () => {
  it('filtre par statut avec les compteurs', async () => {
    stubApi(() => json([SUMMARY, { ...SUMMARY, id: 2, ticket: 'FDS-ET-20261105-002', status: 'prete', next_status: 'remise' }]))
    renderWith(<AgentQueuePage />)
    expect(await screen.findByRole('button', { name: 'Toutes (2)' })).toBeInTheDocument()
    await userEvent.click(screen.getByRole('button', { name: 'Prête (1)' }))
    expect(screen.queryByText('FDS-ET-20261105-001')).not.toBeInTheDocument()
    expect(screen.getByText('FDS-ET-20261105-002')).toBeInTheDocument()
  })

  it("propose l'action du prochain statut et l'applique", async () => {
    const fetchMock = stubApi((url, init) => {
      if (init?.method === 'PATCH') {
        return json({ ...SUMMARY, status: 'recue', next_status: 'en_traitement', history: [...HISTORY_SOUMISE, { old_status: 'soumise', new_status: 'recue', changed_at: '2026-11-05T18:00:00Z', author_role: 'agent' }] })
      }
      if (url.endsWith('/requests/1')) return json({ ...SUMMARY, history: HISTORY_SOUMISE })
      return json([SUMMARY])
    })
    renderWith(<AgentQueuePage />)
    await userEvent.click(await screen.findByRole('button', { name: 'FDS-ET-20261105-001' }))
    await userEvent.click(await screen.findByRole('button', { name: 'Accuser réception' }))
    expect(await screen.findByRole('button', { name: 'Démarrer le traitement' })).toBeInTheDocument()
    const patch = fetchMock.mock.calls.find((call) => call[1]?.method === 'PATCH')
    expect(patch?.[0]).toBe('http://localhost:8000/api/v1/requests/1/status')
    expect(JSON.parse(String(patch?.[1]?.body))).toEqual({ status: 'recue' })
  })

  it("affiche le refus de l'API", async () => {
    stubApi((url, init) => {
      if (init?.method === 'PATCH') return json({ detail: "Cette demande vient d'être modifiée par quelqu'un d'autre. Rechargez la page." }, 409)
      if (url.endsWith('/requests/1')) return json({ ...SUMMARY, history: HISTORY_SOUMISE })
      return json([SUMMARY])
    })
    renderWith(<AgentQueuePage />)
    await userEvent.click(await screen.findByRole('button', { name: 'FDS-ET-20261105-001' }))
    await userEvent.click(await screen.findByRole('button', { name: 'Accuser réception' }))
    expect(await screen.findByRole('alert')).toHaveTextContent("modifiée par quelqu'un d'autre")
  })

  it('ne propose aucune action pour une demande remise', async () => {
    stubApi((url) =>
      url.endsWith('/requests/1') ? json({ ...SUMMARY, status: 'remise', next_status: null, history: HISTORY_SOUMISE }) : json([{ ...SUMMARY, status: 'remise', next_status: null }]),
    )
    renderWith(<AgentQueuePage />)
    await userEvent.click(await screen.findByRole('button', { name: 'FDS-ET-20261105-001' }))
    expect(await screen.findByText('Demande terminée : aucune action possible.')).toBeInTheDocument()
  })
})

describe('recherche et filtres (US-018)', () => {
  it('envoie les critères au serveur et dit quand rien ne correspond', async () => {
    const fetchMock = stubApi((url) => {
      if (url.endsWith('/document-types')) return json([{ id: 2, label: 'Attestation', delay_days: 8, requires_study_year: false }])
      return url.includes('q=') ? json([]) : json([SUMMARY])
    })
    renderWith(<AgentQueuePage />)
    expect(await screen.findByText('FDS-ET-20261105-001')).toBeInTheDocument()
    await userEvent.selectOptions(await screen.findByLabelText('Type de document'), '2')
    await userEvent.type(screen.getByLabelText('Rechercher (ticket ou étudiant)'), 'zz')
    expect(await screen.findByText('Aucune demande ne correspond à ces critères.')).toBeInTheDocument()
    const last = fetchMock.mock.calls.map(([url]) => url).filter((u) => u.includes('/requests?')).pop()
    expect(last).toBe('http://localhost:8000/api/v1/requests?type=2&q=zz')
    await userEvent.click(screen.getByRole('button', { name: 'Effacer les filtres' }))
    expect(await screen.findByText('FDS-ET-20261105-001')).toBeInTheDocument()
  })
})

describe('document final (US-019)', () => {
  it("l'agent dépose le PDF sur une demande prête", async () => {
    const READY = { ...SUMMARY, status: 'prete', next_status: 'remise', can_upload_final: true, history: HISTORY_SOUMISE }
    const fetchMock = stubApi((url) => {
      if (url.endsWith('/final-document')) {
        return json({ ...READY, attachments: [{ id: 7, kind: 'document_final', filename: 'releve.pdf', content_type: 'application/pdf', size: 2048, uploaded_at: '2026-11-06T12:00:00Z', deleted_at: null }] }, 201)
      }
      if (url.endsWith('/requests/1')) return json(READY)
      return json([{ ...SUMMARY, status: 'prete' }])
    })
    renderWith(<AgentQueuePage />)
    await userEvent.click(await screen.findByRole('button', { name: 'FDS-ET-20261105-001' }))
    const button = await screen.findByRole('button', { name: 'Déposer le document' })
    expect(button).toBeDisabled()
    await userEvent.upload(screen.getByLabelText('Déposer le document final (PDF)'), new File(['%PDF-1.4'], 'releve.pdf', { type: 'application/pdf' }))
    await userEvent.click(button)
    expect(await screen.findByText('Document final déposé ✓')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Télécharger le document' })).toBeInTheDocument()
    const call = fetchMock.mock.calls.find(([url]) => url.endsWith('/final-document'))
    expect(call?.[1]?.method).toBe('POST')
  })
})

describe('file en lecture seule pour le responsable', () => {
  it("n'offre aucune action au responsable", async () => {
    sessionRole = 'responsable'
    stubApi((url) => (url.endsWith('/requests/1') ? json({ ...SUMMARY, next_status: null, history: HISTORY_SOUMISE }) : json([{ ...SUMMARY, next_status: null }])))
    renderWith(<AgentQueuePage />)
    expect(await screen.findByRole('heading', { level: 1, name: 'Demandes du service' })).toBeInTheDocument()
    await userEvent.click(await screen.findByRole('button', { name: 'FDS-ET-20261105-001' }))
    expect(await screen.findByText(/Lecture seule/)).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Accuser réception' })).not.toBeInTheDocument()
  })
})

describe('Mes demandes', () => {
  beforeEach(() => {
    sessionRole = 'etudiant'
  })

  it('montre la frise, le message « prêt » et l’historique avec « Vous »', async () => {
    const history = [
      ...HISTORY_SOUMISE,
      { old_status: 'soumise', new_status: 'recue', changed_at: '2026-11-05T18:00:00Z', author_role: 'agent' },
      { old_status: 'recue', new_status: 'en_traitement', changed_at: '2026-11-05T19:00:00Z', author_role: 'agent' },
      { old_status: 'en_traitement', new_status: 'prete', changed_at: '2026-11-05T20:00:00Z', author_role: 'agent' },
    ]
    stubApi((url) =>
      url.endsWith('/my-requests') ? json([{ ...SUMMARY, status: 'prete' }]) : json({ ...SUMMARY, status: 'prete', next_status: 'remise', history }),
    )
    renderWith(<MyRequestsPage />)
    expect(await screen.findByText('Votre document est prêt.')).toBeInTheDocument()
    const steps = screen.getByRole('list', { name: 'Étapes de la demande' })
    expect(within(steps).getByText(/étape en cours/)).toBeInTheDocument()
    expect(within(steps).getAllByText(/étape faite/)).toHaveLength(3)
    expect(screen.getByText('Vous')).toBeInTheDocument()
    expect(screen.getAllByText('Agent administratif')).toHaveLength(3)
  })

  it("invite à faire une demande quand il n'y en a aucune", async () => {
    stubApi(() => json([]))
    renderWith(<MyRequestsPage />)
    expect(await screen.findByRole('link', { name: 'Faire une demande' })).toBeInTheDocument()
  })
})

describe('lien d’un e-mail (US-021)', () => {
  beforeEach(() => {
    sessionRole = 'etudiant'
  })

  it('ouvre la demande donnée par ?demande=', async () => {
    const SECOND = { ...SUMMARY, id: 2, ticket: 'FDS-ET-20261105-002' }
    const fetchMock = stubApi((url) => {
      if (url.endsWith('/my-requests')) return json([SUMMARY, SECOND])
      if (url.endsWith('/requests/2')) return json({ ...SECOND, next_status: null, history: HISTORY_SOUMISE })
      return json({ ...SUMMARY, next_status: null, history: HISTORY_SOUMISE })
    })
    const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
    render(
      <QueryClientProvider client={client}>
        <MemoryRouter initialEntries={['/mes-demandes?demande=2']}>
          <MyRequestsPage />
        </MemoryRouter>
      </QueryClientProvider>,
    )
    await screen.findByText('Historique des statuts')
    const details = fetchMock.mock.calls.map(([url]) => url).filter((u) => /\/requests\/\d+$/.test(u))
    expect(details).toEqual(['http://localhost:8000/api/v1/requests/2'])
  })
})

describe('archives (US-022)', () => {
  beforeEach(() => {
    sessionRole = 'etudiant'
  })

  it("l'onglet Archives demande les archives au serveur", async () => {
    const fetchMock = stubApi((url) => (url.endsWith('/my-requests?archived=true') ? json([]) : json([SUMMARY]).clone()))
    renderWith(<MyRequestsPage />)
    await userEvent.click(await screen.findByRole('tab', { name: 'Archives' }))
    expect(await screen.findByText(/Aucune demande archivée/)).toBeInTheDocument()
    expect(fetchMock.mock.calls.some(([url]) => url.endsWith('/my-requests?archived=true'))).toBe(true)
    expect(screen.getByRole('tab', { name: 'Archives' })).toHaveAttribute('aria-selected', 'true')
  })
})

describe('document final chez l’étudiant (correctif US-019)', () => {
  beforeEach(() => {
    sessionRole = 'etudiant'
  })

  it('met le document final en avant avec un bouton de téléchargement', async () => {
    const FINAL = { id: 7, kind: 'document_final', filename: 'releve.pdf', content_type: 'application/pdf', size: 2048, uploaded_at: '2026-11-07T12:00:00Z', deleted_at: null }
    const CARD = { id: 6, kind: 'carte', filename: 'carte.pdf', content_type: 'application/pdf', size: 1024, uploaded_at: '2026-11-05T17:00:00Z', deleted_at: null }
    stubApi((url) =>
      url.endsWith('/my-requests')
        ? json([{ ...SUMMARY, status: 'prete' }])
        : json({ ...SUMMARY, status: 'prete', next_status: null, history: HISTORY_SOUMISE, attachments: [CARD, FINAL] }),
    )
    renderWith(<MyRequestsPage />)
    expect(await screen.findByText('Votre document final est disponible.')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Télécharger le document final' })).toBeInTheDocument()
  })

  it("n'affiche rien tant qu'aucun document final n'est déposé", async () => {
    stubApi((url) =>
      url.endsWith('/my-requests') ? json([{ ...SUMMARY, status: 'prete' }]) : json({ ...SUMMARY, status: 'prete', next_status: null, history: HISTORY_SOUMISE, attachments: [] }),
    )
    renderWith(<MyRequestsPage />)
    expect(await screen.findByText('Votre document est prêt.')).toBeInTheDocument()
    expect(screen.queryByText('Votre document final est disponible.')).not.toBeInTheDocument()
  })
})

describe('frise des statuts', () => {
  beforeEach(() => {
    sessionRole = 'etudiant'
  })

  it('marque Remise comme faite, sans étape en cours', async () => {
    const history = [{ old_status: 'prete', new_status: 'remise', changed_at: '2026-11-05T21:00:00Z', author_role: 'agent' }]
    stubApi((url) =>
      url.endsWith('/my-requests') ? json([{ ...SUMMARY, status: 'remise' }]) : json({ ...SUMMARY, status: 'remise', next_status: null, history }),
    )
    renderWith(<MyRequestsPage />)
    const steps = await screen.findByRole('list', { name: 'Étapes de la demande' })
    expect(within(steps).getAllByText(/étape faite/)).toHaveLength(5)
    expect(within(steps).queryByText(/étape en cours/)).not.toBeInTheDocument()
  })
})

describe('rejet avec motif (US-012)', () => {
  it("l'agent rejette avec un motif obligatoire", async () => {
    const fetchMock = stubApi((url, init) => {
      if (url.endsWith('/reject')) {
        return json({ ...SUMMARY, status: 'rejetee', next_status: null, can_reject: false, rejection_reason: 'Carte illisible', history: HISTORY_SOUMISE })
      }
      if (url.endsWith('/requests/1')) return json({ ...SUMMARY, status: 'recue', next_status: 'en_traitement', can_reject: true, history: HISTORY_SOUMISE })
      void init
      return json([{ ...SUMMARY, status: 'recue', can_reject: true }])
    })
    renderWith(<AgentQueuePage />)
    await userEvent.click(await screen.findByRole('button', { name: 'FDS-ET-20261105-001' }))
    const button = await screen.findByRole('button', { name: 'Rejeter avec ce motif' })
    expect(button).toBeDisabled()
    await userEvent.type(screen.getByLabelText('Rejeter la demande'), 'Carte illisible')
    await userEvent.click(button)
    expect(await screen.findByText('Carte illisible')).toBeInTheDocument()
    const call = fetchMock.mock.calls.find(([url]) => url.endsWith('/reject'))
    expect(JSON.parse(String(call?.[1]?.body))).toEqual({ reason: 'Carte illisible' })
  })

  it("l'étudiant voit le motif et peut refaire une demande", async () => {
    sessionRole = 'etudiant'
    stubApi((url) =>
      url.endsWith('/my-requests')
        ? json([{ ...SUMMARY, status: 'rejetee', rejection_reason: 'Carte illisible' }])
        : json({ ...SUMMARY, status: 'rejetee', next_status: null, rejection_reason: 'Carte illisible', history: HISTORY_SOUMISE }),
    )
    renderWith(<MyRequestsPage />)
    expect(await screen.findByText('Votre demande a été rejetée.')).toBeInTheDocument()
    expect(screen.getByText('Carte illisible')).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'Faire une nouvelle demande' })).toHaveAttribute('href', '/nouvelle-demande')
  })
})

describe('modifier et annuler (US-013)', () => {
  beforeEach(() => {
    sessionRole = 'etudiant'
  })

  it("propose Modifier et Annuler pour une demande Soumise, et annule après confirmation", async () => {
    vi.spyOn(window, 'confirm').mockReturnValue(true)
    const fetchMock = stubApi((url, init) => {
      if (url.endsWith('/cancel')) return json({ ...SUMMARY, status: 'annulee', next_status: null, can_edit: false, history: HISTORY_SOUMISE })
      if (url.endsWith('/my-requests')) return json([{ ...SUMMARY, can_edit: true }])
      void init
      return json({ ...SUMMARY, next_status: null, can_edit: true, history: HISTORY_SOUMISE })
    })
    renderWith(<MyRequestsPage />)
    expect(await screen.findByRole('button', { name: 'Modifier' })).toBeInTheDocument()
    await userEvent.click(screen.getByRole('button', { name: 'Annuler la demande' }))
    expect(fetchMock.mock.calls.some(([url, init]) => url.endsWith('/requests/1/cancel') && init?.method === 'POST')).toBe(true)
  })

  it("n'affiche rien pour une demande déjà reçue", async () => {
    stubApi((url) =>
      url.endsWith('/my-requests') ? json([{ ...SUMMARY, status: 'recue', can_edit: false }]) : json({ ...SUMMARY, status: 'recue', next_status: null, can_edit: false, history: HISTORY_SOUMISE }),
    )
    renderWith(<MyRequestsPage />)
    await screen.findByText('Historique des statuts')
    expect(screen.queryByRole('button', { name: 'Modifier' })).not.toBeInTheDocument()
  })
})

