import { Link } from 'react-router-dom'
import { useShellSession } from '../../../entities/session'
import { AppShell, Card } from '../../../shared/ui'
import { ServiceIntro } from './ServiceIntro'

/**
 * Page d'accueil. Pour un visiteur, le panneau latéral présente le service (US-029) ;
 * un utilisateur connecté y garde son menu.
 */
export function HomePage() {
  const shell = useShellSession('/')

  return (
    <AppShell title="Accueil" {...shell} sidebar={<ServiceIntro />}>
      <div className="mx-auto max-w-3xl space-y-6">
        <Card>
          <h2 className="text-xl font-bold text-ink">Vos démarches administratives, simplifiées.</h2>
          <p className="mt-2 text-muted">
            Déposez vos demandes à la Faculté des Sciences et suivez leur avancement sans vous déplacer.
          </p>
          <Link
            to="/inscription"
            className="mt-4 inline-block rounded-lg bg-primary px-5 py-3 font-semibold text-white hover:bg-primary-dark focus:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2"
          >
            Créer un compte étudiant
          </Link>
        </Card>
      </div>
    </AppShell>
  )
}
