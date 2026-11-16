import type { ReactNode } from 'react'
import { Link } from 'react-router-dom'
import { config } from '../config'
import { BackButton } from './BackButton'

/**
 * Gabarit des écrans de compte (connexion, inscription, mot de passe oublié),
 * d'après la maquette A.1 : panneau bleu nuit à gauche, formulaire à droite.
 */
export function AuthLayout({ title, subtitle, children }: { title: string; subtitle: string; children: ReactNode }) {
  return (
    <div className="flex min-h-screen flex-col md:flex-row">
      <section
        className="relative flex flex-col justify-between bg-cover bg-center px-8 py-10 text-white [text-shadow:0_1px_2px_rgb(0_0_0/0.9),0_0_10px_rgb(0_0_0/0.6)] md:w-1/2 md:px-14"
        style={{ backgroundImage: `url(${config.backgroundImage})` }}
      >
        {/* Voile allégé (US-026) : la photo se voit ; le texte blanc garde une ombre portée pour rester lisible. */}
        <div aria-hidden="true" className="absolute inset-0 bg-gradient-to-b from-navy-900/60 via-navy-900/20 to-navy-900/60" />
        <div className="relative">
          <Link to="/" className="flex items-center gap-3 focus:outline-none focus-visible:ring-2 focus-visible:ring-accent">
            <span className="flex h-11 w-11 items-center justify-center rounded-lg bg-primary text-lg font-bold">FA</span>
            <span className="text-xl font-bold">
              FDS <span className="text-accent">ADMIN</span>
            </span>
          </Link>
          <h2 className="mt-12 text-4xl leading-tight font-bold md:mt-24 md:text-5xl">Vos démarches administratives, simplifiées.</h2>
          <p className="mt-6 max-w-lg text-lg text-blue-100">
            Déposez vos demandes à la Faculté des Sciences et suivez leur avancement sans vous déplacer.
          </p>
          <ul className="mt-8 space-y-3 text-lg">
            <li>✓ Un numéro de ticket pour chaque demande</li>
            <li>✓ Le statut de votre demande à tout moment</li>
            <li>✓ Un e-mail à chaque changement important</li>
          </ul>
        </div>
        <p className="relative mt-10 font-semibold text-accent">Faculté des Sciences · Université d'État d'Haïti</p>
      </section>

      <main className="flex flex-1 items-center justify-center bg-white px-6 py-12">
        <div className="w-full max-w-md">
          <BackButton className="-ml-2 mb-4" />
          <h1 className="text-4xl font-bold text-ink">{title}</h1>
          <p className="mt-2 text-muted">{subtitle}</p>
          <div className="mt-8">{children}</div>
        </div>
      </main>
    </div>
  )
}
