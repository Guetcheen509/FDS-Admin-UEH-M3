import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { Link, MemoryRouter, Route, Routes } from 'react-router-dom'
import { AppShell, AuthLayout } from '../../src/shared/ui'

/** Trois écrans minimaux : l'accueil, une page de l'application, un écran de compte. */
function TestRoutes() {
  return (
    <Routes>
      <Route
        path="/"
        element={
          <AppShell title="Accueil" showBack={false}>
            <Link to="/mes-demandes">Aller à mes demandes</Link>
          </AppShell>
        }
      />
      <Route
        path="/mes-demandes"
        element={
          <AppShell title="Mes demandes">
            <Link to="/connexion">Aller à la connexion</Link>
          </AppShell>
        }
      />
      <Route
        path="/connexion"
        element={
          <AuthLayout title="Connexion" subtitle="Accédez à votre espace.">
            formulaire
          </AuthLayout>
        }
      />
    </Routes>
  )
}

describe('bouton « Retour » (US-030)', () => {
  it("n'apparaît pas sur l'accueil", () => {
    render(
      <MemoryRouter initialEntries={['/']}>
        <TestRoutes />
      </MemoryRouter>,
    )
    expect(screen.queryByRole('button', { name: /Retour/ })).not.toBeInTheDocument()
  })

  it('ramène à la page précédente, dans les deux gabarits', async () => {
    render(
      <MemoryRouter initialEntries={['/']}>
        <TestRoutes />
      </MemoryRouter>,
    )
    await userEvent.click(screen.getByRole('link', { name: 'Aller à mes demandes' }))
    await userEvent.click(screen.getByRole('link', { name: 'Aller à la connexion' }))
    expect(screen.getByRole('heading', { level: 1, name: 'Connexion' })).toBeInTheDocument()

    await userEvent.click(screen.getByRole('button', { name: /Retour/ }))
    expect(screen.getByRole('heading', { level: 1, name: 'Mes demandes' })).toBeInTheDocument()

    await userEvent.click(screen.getByRole('button', { name: /Retour/ }))
    expect(screen.getByRole('heading', { level: 1, name: 'Accueil' })).toBeInTheDocument()
  })

  it("mène à l'accueil quand la page a été ouverte directement", async () => {
    render(
      <MemoryRouter initialEntries={['/connexion']}>
        <TestRoutes />
      </MemoryRouter>,
    )
    await userEvent.click(screen.getByRole('button', { name: /Retour/ }))
    expect(screen.getByRole('heading', { level: 1, name: 'Accueil' })).toBeInTheDocument()
  })
})
