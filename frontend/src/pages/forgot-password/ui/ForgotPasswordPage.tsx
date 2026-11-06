import { useMutation } from '@tanstack/react-query'
import { useState, type FormEvent } from 'react'
import { Link } from 'react-router-dom'
import { forgotPassword } from '../../../shared/api'
import { AuthLayout } from '../../../shared/ui'

const label = 'block text-sm font-semibold tracking-wide text-muted uppercase'
const input =
  'mt-2 w-full rounded-lg border border-slate-300 bg-white px-4 py-3 text-ink focus:border-primary focus:outline-none focus-visible:ring-2 focus-visible:ring-primary'
const button =
  'w-full rounded-lg bg-primary px-6 py-4 text-lg font-semibold text-white hover:bg-primary-dark focus:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 disabled:opacity-60'

/** Mot de passe oublié (US-010), au gabarit de la maquette A.1. */
export function ForgotPasswordPage() {
  const [email, setEmail] = useState('')
  const mutation = useMutation({ mutationFn: (address: string) => forgotPassword(address) })

  function handleSubmit(event: FormEvent) {
    event.preventDefault()
    mutation.mutate(email)
  }

  return (
    <AuthLayout title="Mot de passe oublié" subtitle="Recevez par e-mail un lien pour en choisir un nouveau.">
      {mutation.isSuccess ? (
        <div className="space-y-4">
          <p role="status" className="rounded-lg bg-green-50 px-4 py-3 text-success">
            {mutation.data}
          </p>
          <p className="text-muted">Pensez à regarder dans les courriers indésirables.</p>
          <Link to="/connexion" className="font-semibold text-primary underline-offset-2 hover:underline">
            Retour à la connexion
          </Link>
        </div>
      ) : (
        <form onSubmit={handleSubmit} noValidate className="space-y-6">
          <div>
            <label htmlFor="email" className={label}>Adresse e-mail</label>
            <input id="email" type="email" required autoComplete="email" value={email} onChange={(e) => setEmail(e.target.value)} className={input} />
          </div>
          {mutation.isError && (
            <p role="alert" className="rounded-lg bg-red-50 px-4 py-3 text-danger">
              {mutation.error.message}
            </p>
          )}
          <button type="submit" disabled={!email || mutation.isPending} className={button}>
            {mutation.isPending ? 'Envoi…' : 'Envoyer le lien'}
          </button>
          <p className="text-center">
            <Link to="/connexion" className="font-semibold text-primary underline-offset-2 hover:underline">
              Retour à la connexion
            </Link>
          </p>
        </form>
      )}
    </AuthLayout>
  )
}
