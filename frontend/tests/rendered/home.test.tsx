import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import { HomePage } from '../../src/pages/home'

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
    vi.stubGlobal('fetch', vi.fn(() => new Promise(() => {})))
    renderHome()
    expect(screen.getByRole('heading', { level: 1, name: 'Accueil' })).toBeInTheDocument()
    expect(screen.getByText('FA')).toBeInTheDocument()
    expect(screen.getByTestId('page-background').getAttribute('style')).toContain('/images/campus-fds.webp')
    expect(screen.getByTestId('page-background')).toHaveAttribute('aria-hidden', 'true')
  })

  it('annonce une API disponible', async () => {
    vi.stubGlobal('fetch', vi.fn(async () => new Response(JSON.stringify({ status: 'ok' }), { status: 200 })))
    renderHome()
    expect(await screen.findByText('✓ API disponible')).toBeInTheDocument()
  })

  it('annonce une API indisponible et propose de réessayer', async () => {
    const fetchMock = vi.fn(async () => new Response('', { status: 503 }))
    vi.stubGlobal('fetch', fetchMock)
    renderHome()
    expect(await screen.findByText(/L'API ne répond pas/)).toBeInTheDocument()
    await userEvent.click(screen.getByRole('button', { name: 'Réessayer' }))
    expect(fetchMock).toHaveBeenCalledTimes(2)
  })
})
