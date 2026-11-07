import { useMutation, useQueryClient } from '@tanstack/react-query'
import { useState, type FormEvent } from 'react'
import { Link, useNavigate, useSearchParams } from 'react-router-dom'
import { homePathForRole, SESSION_QUERY_KEY } from '../../../entities/session'
import { login } from '../../../shared/api'
import { AuthLayout } from '../../../shared/ui'
import { safeNextPath } from '../lib/safeNextPath'

const label = 'block text-sm font-semibold tracking-wide text-muted uppercase'
const input =
  'mt-2 w-full rounded-lg border border-slate-300 bg-white px-4 py-3 text-ink focus:border-primary focus:outline-none focus-visible:ring-2 focus-visible:ring-primary'

/** Connexion (US-007), d'après la maquette A.1. */
export function LoginPage() {
  const navigate = useNavigate()
  const next = safeNextPath(useSearchParams()[0].get('suite'))
  const queryClient = useQueryClient()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const mutation = useMutation({
    mutationFn: (values: { email: string; password: string }) => login(values.email, values.password),
    onSuccess: ({ account }) => {
      queryClient.setQueryData(SESSION_QUERY_KEY, account)
      navigate(next ?? homePathForRole(account.role))
    },
  })

  function handleSubmit(event: FormEvent) {
    event.preventDefault()
    mutation.mutate({ email, password })
  }

  return (
    <AuthLayout title="Connexion" subtitle="Accédez à votre espace pour suivre vos demandes.">
      <form onSubmit={handleSubmit} noValidate className="space-y-6">
        <div>
          <label htmlFor="email" className={label}>Adresse e-mail</label>
          <input
            id="email"
            type="email"
            required
            autoComplete="username"
            placeholder="vous@exemple.com"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            className={input}
          />
        </div>
        <div>
          <label htmlFor="password" className={label}>Mot de passe</label>
          <input
            id="password"
            type="password"
            required
            autoComplete="current-password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className={input}
          />
        </div>

        <p className="-mt-3 text-right">
          <Link to="/mot-de-passe-oublie" className="text-sm font-semibold text-primary underline-offset-2 hover:underline">
            Mot de passe oublié ?
          </Link>
        </p>

        {mutation.isError && (
          <p role="alert" className="rounded-lg bg-red-50 px-4 py-3 text-danger">
            {mutation.error.message}
          </p>
        )}

        <button
          type="submit"
          disabled={mutation.isPending || !email || !password}
          className="w-full rounded-lg bg-primary px-6 py-4 text-lg font-semibold text-white hover:bg-primary-dark focus:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 disabled:opacity-60"
        >
          {mutation.isPending ? 'Connexion…' : 'Se connecter'}
        </button>
        <p className="text-center text-sm text-muted">
          Étudiants, agents et responsables administratifs utilisent le même point d'entrée.
        </p>
        <p className="text-center text-muted">
          Pas encore de compte ?{' '}
          <Link to="/inscription" className="font-semibold text-primary underline-offset-2 hover:underline">
            Créer un compte étudiant
          </Link>
        </p>
      </form>
    </AuthLayout>
  )
}
