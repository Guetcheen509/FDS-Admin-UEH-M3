import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import { RegisterPage } from '../../src/pages/register'

const ACCOUNT = { id: 5, first_name: 'Joas', last_name: 'Noël', email: 'joas@exemple.com', student_number: 'EN-2024-001', role: 'etudiant' }

function renderPage() {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  return render(
    <QueryClientProvider client={client}>
      <MemoryRouter>
        <RegisterPage />
      </MemoryRouter>
    </QueryClientProvider>,
  )
}

async function fill(password = 'motdepasse8', confirm = password) {
  await userEvent.type(screen.getByLabelText('Prénom'), 'Joas')
  await userEvent.type(screen.getByLabelText('Nom'), 'Noël')
  await userEvent.type(screen.getByLabelText('Adresse e-mail'), 'joas@exemple.com')
  await userEvent.type(screen.getByLabelText('Matricule'), 'EN-2024-001')
  await userEvent.type(screen.getByLabelText('Mot de passe'), password)
  await userEvent.type(screen.getByLabelText('Confirmer le mot de passe'), confirm)
}

afterEach(() => vi.unstubAllGlobals())

describe('page Créer un compte', () => {
  it('crée le compte et le confirme', async () => {
    const fetchMock = vi.fn(async (_url: string, _init?: RequestInit) => new Response(JSON.stringify(ACCOUNT), { status: 201 }))
    vi.stubGlobal('fetch', fetchMock)
    renderPage()
    await fill()
    await userEvent.click(screen.getByRole('button', { name: 'Créer mon compte' }))
    expect(await screen.findByText(/Votre compte étudiant est créé, Joas/)).toBeInTheDocument()
    const [url, init] = fetchMock.mock.calls[0]
    expect(url).toBe('http://localhost:8000/api/v1/auth/register')
    expect(JSON.parse(String(init?.body))).toEqual({
      first_name: 'Joas',
      last_name: 'Noël',
      email: 'joas@exemple.com',
      student_number: 'EN-2024-001',
      password: 'motdepasse8',
    })
  })

  it("refuse deux mots de passe différents sans appeler l'API", async () => {
    const fetchMock = vi.fn()
    vi.stubGlobal('fetch', fetchMock)
    renderPage()
    await fill('motdepasse8', 'motdepasse9')
    await userEvent.click(screen.getByRole('button', { name: 'Créer mon compte' }))
    expect(screen.getByRole('alert')).toHaveTextContent('Les deux mots de passe ne sont pas identiques.')
    expect(fetchMock).not.toHaveBeenCalled()
  })

  it('refuse un mot de passe trop court', async () => {
    vi.stubGlobal('fetch', vi.fn())
    renderPage()
    await fill('court', 'court')
    await userEvent.click(screen.getByRole('button', { name: 'Créer mon compte' }))
    expect(screen.getByRole('alert')).toHaveTextContent('au moins 8 caractères')
  })

  it("affiche le refus de l'API", async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async () => new Response(JSON.stringify({ detail: 'Un compte existe déjà avec cette adresse e-mail.' }), { status: 409 })),
    )
    renderPage()
    await fill()
    await userEvent.click(screen.getByRole('button', { name: 'Créer mon compte' }))
    expect(await screen.findByRole('alert')).toHaveTextContent('Un compte existe déjà avec cette adresse e-mail.')
  })
})
