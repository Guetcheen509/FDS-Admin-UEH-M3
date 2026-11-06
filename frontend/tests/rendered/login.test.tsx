import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { LoginPage } from '../../src/pages/login'
import { HomePage } from '../../src/pages/home'

const ACCOUNT = { id: 5, first_name: 'Joas', last_name: 'Noël', email: 'joas@exemple.com', student_number: 'EN-1', role: 'etudiant' }
const LOGIN = { access_token: 'jeton-de-test', token_type: 'bearer', expires_at: '2026-11-06T20:00:00Z', account: ACCOUNT }
const json = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status })

function renderAt(path: string) {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  return render(
    <QueryClientProvider client={client}>
      <MemoryRouter initialEntries={[path]}>
        <Routes>
          <Route path="/connexion" element={<LoginPage />} />
          <Route path="/mes-demandes" element={<p>Espace étudiant</p>} />
          <Route path="/agent" element={<p>Espace agent</p>} />
          <Route path="/" element={<HomePage />} />
        </Routes>
      </MemoryRouter>
    </QueryClientProvider>,
  )
}

async function submit(email = 'joas@exemple.com', password = 'motdepasse8') {
  await userEvent.type(screen.getByLabelText('Adresse e-mail'), email)
  await userEvent.type(screen.getByLabelText('Mot de passe'), password)
  await userEvent.click(screen.getByRole('button', { name: 'Se connecter' }))
}

beforeEach(() => localStorage.clear())
afterEach(() => vi.unstubAllGlobals())

describe('connexion', () => {
  it("connecte l'étudiant, garde le jeton et l'envoie vers ses demandes", async () => {
    vi.stubGlobal('fetch', vi.fn(async () => json(LOGIN)))
    renderAt('/connexion')
    await submit()
    expect(await screen.findByText('Espace étudiant')).toBeInTheDocument()
    expect(localStorage.getItem('fds-admin.token')).toBe('jeton-de-test')
  })

  it("envoie l'agent vers la file des demandes", async () => {
    vi.stubGlobal('fetch', vi.fn(async () => json({ ...LOGIN, account: { ...ACCOUNT, role: 'agent' } })))
    renderAt('/connexion')
    await submit()
    expect(await screen.findByText('Espace agent')).toBeInTheDocument()
  })

  it("affiche le refus de l'API sans garder de jeton", async () => {
    vi.stubGlobal('fetch', vi.fn(async () => json({ detail: 'Adresse e-mail ou mot de passe incorrect.' }, 401)))
    renderAt('/connexion')
    await submit()
    expect(await screen.findByRole('alert')).toHaveTextContent('Adresse e-mail ou mot de passe incorrect.')
    expect(localStorage.getItem('fds-admin.token')).toBeNull()
  })

  it('affiche le blocage', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async () => json({ detail: 'Trop de tentatives : ce compte est bloqué pour 15 minutes. Réessayez dans 15 minutes.' }, 423)),
    )
    renderAt('/connexion')
    await submit()
    expect(await screen.findByRole('alert')).toHaveTextContent('bloqué pour 15 minutes')
  })
})

describe('session dans la coque', () => {
  it("affiche le compte connecté, envoie le jeton, et la déconnexion l'efface", async () => {
    localStorage.setItem('fds-admin.token', 'jeton-de-test')
    const fetchMock = vi.fn(async (url: string, _init?: RequestInit) =>
      url.endsWith('/auth/me') ? json(ACCOUNT) : json({ status: 'ok' }),
    )
    vi.stubGlobal('fetch', fetchMock)
    renderAt('/')
    expect(await screen.findByText('Joas Noël')).toBeInTheDocument()
    const meCall = fetchMock.mock.calls.find(([url]) => url.endsWith('/auth/me'))
    const headers = (meCall?.[1]?.headers ?? {}) as Record<string, string>
    expect(headers.Authorization).toBe('Bearer jeton-de-test')
    await userEvent.click(screen.getByRole('button', { name: 'Se déconnecter' }))
    expect(localStorage.getItem('fds-admin.token')).toBeNull()
  })

  it('propose de se connecter sans session', async () => {
    vi.stubGlobal('fetch', vi.fn(async () => json({ status: 'ok' })))
    renderAt('/')
    expect(await screen.findByRole('link', { name: 'Se connecter' })).toHaveAttribute('href', '/connexion')
  })

  it('efface un jeton refusé par l’API (401)', async () => {
    localStorage.setItem('fds-admin.token', 'jeton-expire')
    vi.stubGlobal(
      'fetch',
      vi.fn(async (url: string) => (url.endsWith('/auth/me') ? json({ detail: 'Connectez-vous pour continuer.' }, 401) : json({ status: 'ok' }))),
    )
    renderAt('/')
    expect(await screen.findByRole('link', { name: 'Se connecter' })).toBeInTheDocument()
    expect(localStorage.getItem('fds-admin.token')).toBeNull()
  })
})
