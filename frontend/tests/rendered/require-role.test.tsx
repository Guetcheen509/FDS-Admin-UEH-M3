import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { RequireRole } from '../../src/app/RequireRole'

const json = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status })

function renderGuarded(role: string | null) {
  if (role) {
    localStorage.setItem('fds-admin.token', 'jeton-de-test')
    vi.stubGlobal(
      'fetch',
      vi.fn(async () => json({ id: 1, first_name: 'A', last_name: 'B', email: 'a@exemple.com', student_number: null, role })),
    )
  }
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  return render(
    <QueryClientProvider client={client}>
      <MemoryRouter initialEntries={['/mes-demandes']}>
        <Routes>
          <Route
            path="/mes-demandes"
            element={
              <RequireRole roles={['etudiant']}>
                <p>Page étudiante</p>
              </RequireRole>
            }
          />
          <Route path="/connexion" element={<p>Page de connexion</p>} />
          <Route path="/agent" element={<p>File de l'agent</p>} />
        </Routes>
      </MemoryRouter>
    </QueryClientProvider>,
  )
}

afterEach(() => {
  vi.unstubAllGlobals()
  localStorage.clear()
})

describe('garde des pages privées', () => {
  it('envoie un visiteur vers la connexion', () => {
    renderGuarded(null)
    expect(screen.getByText('Page de connexion')).toBeInTheDocument()
  })

  it('laisse passer le bon rôle', async () => {
    renderGuarded('etudiant')
    expect(await screen.findByText('Page étudiante')).toBeInTheDocument()
  })

  it("renvoie un autre rôle vers son propre espace", async () => {
    renderGuarded('agent')
    expect(await screen.findByText("File de l'agent")).toBeInTheDocument()
  })

  it('envoie vers la connexion si le jeton est refusé', async () => {
    localStorage.setItem('fds-admin.token', 'jeton-expire')
    vi.stubGlobal('fetch', vi.fn(async () => json({ detail: 'Connectez-vous pour continuer.' }, 401)))
    const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
    render(
      <QueryClientProvider client={client}>
        <MemoryRouter initialEntries={['/mes-demandes']}>
          <Routes>
            <Route path="/mes-demandes" element={<RequireRole roles={['etudiant']}><p>Page étudiante</p></RequireRole>} />
            <Route path="/connexion" element={<p>Page de connexion</p>} />
          </Routes>
        </MemoryRouter>
      </QueryClientProvider>,
    )
    expect(await screen.findByText('Page de connexion')).toBeInTheDocument()
  })
})
