import type { ReactNode } from 'react'
import { Link } from 'react-router-dom'
import { config } from '../config'
import { BackButton } from './BackButton'

export type NavItem = { label: string; href: string; active?: boolean }

type AppShellProps = {
  title: string
  navItems?: NavItem[]
  user?: { name: string; role: string }
  /** Affiche « Se déconnecter » quand une session est ouverte. */
  onLogout?: () => void
  /** Affiche « Se connecter » quand aucune session n'est ouverte. */
  showLogin?: boolean
  /**
   * Contenu du panneau latéral quand il n'y a pas de menu (visiteur non connecté, US-029).
   * Masqué sur téléphone, où le panneau est en haut de l'écran et repousserait le contenu.
   */
  sidebar?: ReactNode
  /** Bouton « Retour » au-dessus du titre (US-030) ; l'accueil, point de départ, le désactive. */
  showBack?: boolean
  children: ReactNode
}

/**
 * Coque commune à toutes les pages, d'après les maquettes A.2 et A.4 :
 * photo du campus bien visible en fond sous un voile bleu nuit léger (US-026), panneau latéral avec le
 * logo, en-tête avec le titre, contenu sur cartes blanches (ADR-011).
 */
export function AppShell({
  title,
  navItems = [],
  user,
  onLogout,
  showLogin = false,
  sidebar,
  showBack = true,
  children,
}: AppShellProps) {
  return (
    <div className="relative min-h-screen">
      <div
        aria-hidden="true"
        data-testid="page-background"
        className="fixed inset-0 -z-10 bg-cover bg-center"
        style={{ backgroundImage: `url(${config.backgroundImage})` }}
      >
        <div className="absolute inset-0 bg-gradient-to-b from-navy-900/10 to-transparent" />
      </div>

      <div className="flex min-h-screen flex-col md:flex-row">
        <aside className="bg-navy-900/90 px-5 py-6 text-white backdrop-blur-sm md:w-72 md:shrink-0">
          <Logo />
          {navItems.length > 0 && (
            <nav aria-label="Navigation principale" className="mt-8">
              <ul className="space-y-1">
                {navItems.map((item) => (
                  <li key={item.href}>
                    <Link
                      to={item.href}
                      aria-current={item.active ? 'page' : undefined}
                      className={`block rounded-lg px-4 py-3 text-base focus:outline-none focus-visible:ring-2 focus-visible:ring-accent ${
                        item.active ? 'bg-navy-600 font-semibold' : 'hover:bg-navy-600/60'
                      }`}
                    >
                      {item.label}
                    </Link>
                  </li>
                ))}
              </ul>
            </nav>
          )}
          {navItems.length === 0 && sidebar && <div className="mt-8 hidden md:block">{sidebar}</div>}
        </aside>

        <div className="flex flex-1 flex-col">
          <header className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-200 bg-white px-4 py-4 sm:px-6 sm:py-5 md:px-10">
            <div className="w-full sm:w-auto">
              {showBack && <BackButton className="-ml-2 mb-1" />}
              <h1 className="text-xl font-bold text-ink sm:text-2xl">{title}</h1>
            </div>
            <div className="flex w-full items-center justify-between gap-3 sm:w-auto sm:justify-end sm:gap-4">
              {user && (
                <div className="flex min-w-0 items-center gap-3 sm:text-right">
                  <div>
                    <p className="font-semibold text-ink">{user.name}</p>
                    <p className="text-sm text-muted">{user.role}</p>
                  </div>
                  <span className="flex h-11 w-11 items-center justify-center rounded-full bg-navy-900 font-semibold text-white">
                    {initials(user.name)}
                  </span>
                </div>
              )}
              {onLogout && (
                <button
                  type="button"
                  onClick={onLogout}
                  className="shrink-0 whitespace-nowrap rounded-lg border border-slate-300 px-4 py-2 font-semibold text-ink hover:bg-slate-50 focus:outline-none focus-visible:ring-2 focus-visible:ring-primary"
                >
                  Se déconnecter
                </button>
              )}
              {showLogin && (
                <Link
                  to="/connexion"
                  className="rounded-lg bg-primary px-4 py-2 font-semibold text-white hover:bg-primary-dark focus:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2"
                >
                  Se connecter
                </Link>
              )}
            </div>
          </header>
          <main className="flex-1 p-6 md:p-10">{children}</main>
        </div>
      </div>
    </div>
  )
}

function Logo() {
  return (
    <Link to="/" className="flex items-center gap-3 focus:outline-none focus-visible:ring-2 focus-visible:ring-accent">
      <span className="flex h-11 w-11 items-center justify-center rounded-lg bg-primary text-lg font-bold">FA</span>
      <span className="text-xl font-bold">
        FDS <span className="text-accent">ADMIN</span>
      </span>
    </Link>
  )
}

function initials(name: string): string {
  return name
    .split(/\s+/)
    .filter(Boolean)
    .slice(0, 2)
    .map((part) => part[0].toUpperCase())
    .join('')
}
