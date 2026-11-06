import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { ForgotPasswordPage } from '../../src/pages/forgot-password'
import { ResetPasswordPage } from '../../src/pages/reset-password'

const json = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status })

function renderAt(path: string) {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  return render(
    <QueryClientProvider client={client}>
      <MemoryRouter initialEntries={[path]}>
        <Routes>
          <Route path="/mot-de-passe-oublie" element={<ForgotPasswordPage />} />
          <Route path="/reinitialiser-mot-de-passe" element={<ResetPasswordPage />} />
        </Routes>
      </MemoryRouter>
    </QueryClientProvider>,
  )
}

afterEach(() => vi.unstubAllGlobals())

describe('mot de passe oublié', () => {
  it("envoie l'adresse et affiche le message neutre de l'API", async () => {
    const fetchMock = vi.fn(async (_url: string, _init?: RequestInit) => json({ detail: 'Si un compte existe avec cette adresse, un e-mail vient d’être envoyé.' }, 202))
    vi.stubGlobal('fetch', fetchMock)
    renderAt('/mot-de-passe-oublie')
    await userEvent.type(screen.getByLabelText('Adresse e-mail'), 'joas@exemple.com')
    await userEvent.click(screen.getByRole('button', { name: 'Envoyer le lien' }))
    expect(await screen.findByRole('status')).toHaveTextContent('Si un compte existe')
    expect(fetchMock.mock.calls[0][0]).toBe('http://localhost:8000/api/v1/auth/forgot-password')
    expect(JSON.parse(String(fetchMock.mock.calls[0][1]?.body))).toEqual({ email: 'joas@exemple.com' })
  })
})

describe('nouveau mot de passe', () => {
  it('envoie le jeton du lien et le nouveau mot de passe', async () => {
    const fetchMock = vi.fn(async (_url: string, _init?: RequestInit) => json({ detail: 'Votre mot de passe a été changé. Vous pouvez vous connecter.' }))
    vi.stubGlobal('fetch', fetchMock)
    renderAt('/reinitialiser-mot-de-passe?token=abc123')
    await userEvent.type(screen.getByLabelText('Nouveau mot de passe'), 'nouveau-mdp')
    await userEvent.type(screen.getByLabelText('Confirmer le mot de passe'), 'nouveau-mdp')
    await userEvent.click(screen.getByRole('button', { name: 'Changer le mot de passe' }))
    expect(await screen.findByRole('status')).toHaveTextContent('Votre mot de passe a été changé')
    expect(JSON.parse(String(fetchMock.mock.calls[0][1]?.body))).toEqual({ token: 'abc123', password: 'nouveau-mdp' })
  })

  it('refuse deux mots de passe différents sans appeler l’API', async () => {
    const fetchMock = vi.fn()
    vi.stubGlobal('fetch', fetchMock)
    renderAt('/reinitialiser-mot-de-passe?token=abc123')
    await userEvent.type(screen.getByLabelText('Nouveau mot de passe'), 'nouveau-mdp')
    await userEvent.type(screen.getByLabelText('Confirmer le mot de passe'), 'autre-mdp1')
    await userEvent.click(screen.getByRole('button', { name: 'Changer le mot de passe' }))
    expect(screen.getByRole('alert')).toHaveTextContent('ne sont pas identiques')
    expect(fetchMock).not.toHaveBeenCalled()
  })

  it('affiche un lien expiré et propose un nouveau lien', async () => {
    vi.stubGlobal('fetch', vi.fn(async () => json({ detail: "Ce lien n'est plus valable. Demandez-en un nouveau." }, 400)))
    renderAt('/reinitialiser-mot-de-passe?token=vieux')
    await userEvent.type(screen.getByLabelText('Nouveau mot de passe'), 'nouveau-mdp')
    await userEvent.type(screen.getByLabelText('Confirmer le mot de passe'), 'nouveau-mdp')
    await userEvent.click(screen.getByRole('button', { name: 'Changer le mot de passe' }))
    expect(await screen.findByRole('alert')).toHaveTextContent("Ce lien n'est plus valable")
    expect(screen.getByRole('link', { name: 'Demander un nouveau lien' })).toHaveAttribute('href', '/mot-de-passe-oublie')
  })

  it('signale un lien sans jeton', () => {
    renderAt('/reinitialiser-mot-de-passe')
    expect(screen.getByText('Lien incomplet')).toBeInTheDocument()
  })
})
