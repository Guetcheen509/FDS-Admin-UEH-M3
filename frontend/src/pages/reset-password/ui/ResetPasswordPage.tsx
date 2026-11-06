import { useMutation } from '@tanstack/react-query'
import { useState, type FormEvent } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { resetPassword } from '../../../shared/api'
import { AuthLayout } from '../../../shared/ui'

const label = 'block text-sm font-semibold tracking-wide text-muted uppercase'
const input =
  'mt-2 w-full rounded-lg border border-slate-300 bg-white px-4 py-3 text-ink focus:border-primary focus:outline-none focus-visible:ring-2 focus-visible:ring-primary'
const button =
  'w-full rounded-lg bg-primary px-6 py-4 text-lg font-semibold text-white hover:bg-primary-dark focus:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 disabled:opacity-60'

const MIN_PASSWORD_LENGTH = 8

/** Choix d'un nouveau mot de passe depuis le lien reçu par e-mail (US-010). */
export function ResetPasswordPage() {
  const [params] = useSearchParams()
  const token = params.get('token') ?? ''
  const [password, setPassword] = useState('')
  const [confirm, setConfirm] = useState('')
  const [localError, setLocalError] = useState<string | null>(null)
  const mutation = useMutation({ mutationFn: (value: string) => resetPassword(token, value) })

  function handleSubmit(event: FormEvent) {
    event.preventDefault()
    if (password.length < MIN_PASSWORD_LENGTH) return setLocalError('Le mot de passe doit compter au moins 8 caractères.')
    if (password !== confirm) return setLocalError('Les deux mots de passe ne sont pas identiques.')
    setLocalError(null)
    mutation.mutate(password)
  }

  const error = localError ?? (mutation.isError ? mutation.error.message : null)

  if (!token) {
    return (
      <AuthLayout title="Lien incomplet" subtitle="Ce lien ne contient pas de code de réinitialisation.">
        <Link to="/mot-de-passe-oublie" className="font-semibold text-primary underline-offset-2 hover:underline">
          Demander un nouveau lien
        </Link>
      </AuthLayout>
    )
  }

  return (
    <AuthLayout title="Nouveau mot de passe" subtitle="Choisissez le mot de passe de votre compte FDS Admin.">
      {mutation.isSuccess ? (
        <div className="space-y-4">
          <p role="status" className="rounded-lg bg-green-50 px-4 py-3 text-success">
            {mutation.data}
          </p>
          <Link to="/connexion" className="inline-block rounded-lg bg-primary px-6 py-3 font-semibold text-white hover:bg-primary-dark">
            Se connecter
          </Link>
        </div>
      ) : (
        <form onSubmit={handleSubmit} noValidate className="space-y-6">
          <div>
            <label htmlFor="password" className={label}>Nouveau mot de passe</label>
            <input id="password" type="password" required autoComplete="new-password" value={password} onChange={(e) => setPassword(e.target.value)} className={input} />
            <p className="mt-1 text-sm text-muted">8 caractères minimum.</p>
          </div>
          <div>
            <label htmlFor="confirm" className={label}>Confirmer le mot de passe</label>
            <input id="confirm" type="password" required autoComplete="new-password" value={confirm} onChange={(e) => setConfirm(e.target.value)} className={input} />
          </div>
          {error && (
            <p role="alert" className="rounded-lg bg-red-50 px-4 py-3 text-danger">
              {error}{' '}
              {mutation.isError && (
                <Link to="/mot-de-passe-oublie" className="font-semibold underline">
                  Demander un nouveau lien
                </Link>
              )}
            </p>
          )}
          <button type="submit" disabled={mutation.isPending} className={button}>
            {mutation.isPending ? 'Enregistrement…' : 'Changer le mot de passe'}
          </button>
        </form>
      )}
    </AuthLayout>
  )
}
