import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { getApiHealth } from '../../../shared/api'
import { demoStudent, studentNavigation } from '../../../shared/config'
import { useShellSession } from '../../../entities/session'
import { AppShell, Card } from '../../../shared/ui'

/** Page d'accueil provisoire : prouve que le navigateur joint l'API (US-001). */
export function HomePage() {
  const shell = useShellSession(demoStudent)
  const health = useQuery({ queryKey: ['api-health'], queryFn: () => getApiHealth(), retry: false })

  return (
    <AppShell
      title="Accueil"
      navItems={studentNavigation.map((item) => ({ ...item, active: item.href === '/' }))}
      {...shell}
    >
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

        <Card>
          <h2 className="text-sm font-semibold tracking-wide text-muted uppercase">État du service</h2>
          <p role="status" className="mt-2 text-lg font-semibold">
            {health.isPending && <span className="text-muted">Connexion à l'API en cours… (jusqu'à une minute au réveil)</span>}
            {health.isSuccess && health.data.available && <span className="text-success">✓ API disponible</span>}
            {(health.isError || (health.isSuccess && !health.data.available)) && (
              <span className="text-danger">L'API ne répond pas pour le moment. Réessayez dans un instant.</span>
            )}
          </p>
          {health.isError && (
            <button
              type="button"
              onClick={() => health.refetch()}
              className="mt-4 rounded-lg bg-primary px-5 py-3 font-semibold text-white hover:bg-primary-dark focus:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2"
            >
              Réessayer
            </button>
          )}
        </Card>
      </div>
    </AppShell>
  )
}
