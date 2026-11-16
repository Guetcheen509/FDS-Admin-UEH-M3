import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { HomePage } from '../../src/pages/home'
import { AppShell } from '../../src/shared/ui'

function renderHome() {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  return render(
    <QueryClientProvider client={client}>
      <MemoryRouter>
        <HomePage />
      </MemoryRouter>
    </QueryClientProvider>,
  )
}

afterEach(() => vi.unstubAllGlobals())

describe('page d\'accueil', () => {
  it('pose la coque des maquettes et la photo du campus en fond', () => {
    renderHome()
    expect(screen.getByRole('heading', { level: 1, name: 'Accueil' })).toBeInTheDocument()
    expect(screen.getByText('FA')).toBeInTheDocument()
    expect(screen.getByTestId('page-background').getAttribute('style')).toContain('/images/campus-fds.webp')
    expect(screen.getByTestId('page-background')).toHaveAttribute('aria-hidden', 'true')
  })

  it('présente le service au visiteur dans le panneau latéral (US-029)', () => {
    renderHome()
    const intro = screen.getByRole('region', { name: 'Vos démarches à la Faculté des Sciences' })
    expect(intro).toHaveTextContent('Comment ça marche')
    expect(intro).toHaveTextContent('carte d’étudiant')
    expect(intro).toHaveTextContent('numéro de ticket')
    expect(intro).toHaveTextContent('Certificat MPC-II')
    expect(screen.getAllByRole('listitem').length).toBeGreaterThanOrEqual(4)
  })

  it("n'affiche plus d'état technique de l'API (US-029)", () => {
    const fetchMock = vi.fn()
    vi.stubGlobal('fetch', fetchMock)
    renderHome()
    expect(screen.queryByText(/API/)).not.toBeInTheDocument()
    expect(screen.queryByText('État du service')).not.toBeInTheDocument()
    expect(fetchMock).not.toHaveBeenCalled()
  })

  it("garde le menu d'un utilisateur connecté, sans la présentation (US-029)", () => {
    render(
      <MemoryRouter>
        <AppShell title="Accueil" navItems={[{ label: 'Mes demandes', href: '/mes-demandes' }]} sidebar={<p>Présentation</p>}>
          contenu
        </AppShell>
      </MemoryRouter>,
    )
    expect(screen.getByRole('navigation', { name: 'Navigation principale' })).toHaveTextContent('Mes demandes')
    expect(screen.queryByText('Présentation')).not.toBeInTheDocument()
  })
})
