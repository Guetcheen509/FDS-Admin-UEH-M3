import { useMutation } from '@tanstack/react-query'
import { useState, type FormEvent } from 'react'
import { Link } from 'react-router-dom'
import { registerStudent, type Account, type RegisterInput } from '../../../shared/api'
import { AuthLayout } from '../../../shared/ui'

const label = 'block text-sm font-semibold tracking-wide text-muted uppercase'
const input =
  'mt-2 w-full rounded-lg border border-slate-300 bg-white px-4 py-3 text-ink focus:border-primary focus:outline-none focus-visible:ring-2 focus-visible:ring-primary'

const MIN_PASSWORD_LENGTH = 8

/** Inscription d'un étudiant (US-006), au gabarit de la maquette A.1. */
export function RegisterPage() {
  const [created, setCreated] = useState<Account | null>(null)

  return (
    <AuthLayout
      title={created ? 'Compte créé' : 'Créer un compte'}
      subtitle={created ? 'Bienvenue sur FDS Admin.' : 'Réservé aux étudiants de la Faculté des Sciences.'}
    >
      {created ? <Created account={created} /> : <RegisterForm onCreated={setCreated} />}
    </AuthLayout>
  )
}

function RegisterForm({ onCreated }: { onCreated: (account: Account) => void }) {
  const [form, setForm] = useState({ firstName: '', lastName: '', email: '', studentNumber: '', password: '', confirm: '' })
  const [localError, setLocalError] = useState<string | null>(null)
  const mutation = useMutation({ mutationFn: (values: RegisterInput) => registerStudent(values), onSuccess: onCreated })

  const set = (field: keyof typeof form) => (e: { target: { value: string } }) => setForm({ ...form, [field]: e.target.value })

  function handleSubmit(event: FormEvent) {
    event.preventDefault()
    if (form.password.length < MIN_PASSWORD_LENGTH) {
      setLocalError('Le mot de passe doit compter au moins 8 caractères.')
      return
    }
    if (form.password !== form.confirm) {
      setLocalError('Les deux mots de passe ne sont pas identiques.')
      return
    }
    setLocalError(null)
    const { confirm: _confirm, ...values } = form
    void _confirm
    mutation.mutate(values)
  }

  const error = localError ?? (mutation.isError ? mutation.error.message : null)

  return (
    <form onSubmit={handleSubmit} noValidate className="space-y-5">
      <div className="grid gap-5 sm:grid-cols-2">
        <div>
          <label htmlFor="first-name" className={label}>Prénom</label>
          <input id="first-name" required autoComplete="given-name" value={form.firstName} onChange={set('firstName')} className={input} />
        </div>
        <div>
          <label htmlFor="last-name" className={label}>Nom</label>
          <input id="last-name" required autoComplete="family-name" value={form.lastName} onChange={set('lastName')} className={input} />
        </div>
      </div>
      <div>
        <label htmlFor="email" className={label}>Adresse e-mail</label>
        <input id="email" type="email" required autoComplete="email" value={form.email} onChange={set('email')} className={input} />
      </div>
      <div>
        <label htmlFor="student-number" className={label}>Matricule</label>
        <input
          id="student-number"
          required
          aria-describedby="student-number-help"
          value={form.studentNumber}
          onChange={set('studentNumber')}
          className={input}
        />
        <p id="student-number-help" className="mt-1 text-sm text-muted">Le code inscrit sur votre carte d'étudiant.</p>
      </div>
      <div>
        <label htmlFor="password" className={label}>Mot de passe</label>
        <input
          id="password"
          type="password"
          required
          autoComplete="new-password"
          aria-describedby="password-help"
          value={form.password}
          onChange={set('password')}
          className={input}
        />
        <p id="password-help" className="mt-1 text-sm text-muted">8 caractères minimum.</p>
      </div>
      <div>
        <label htmlFor="confirm" className={label}>Confirmer le mot de passe</label>
        <input id="confirm" type="password" required autoComplete="new-password" value={form.confirm} onChange={set('confirm')} className={input} />
      </div>

      {error && (
        <p role="alert" className="rounded-lg bg-red-50 px-4 py-3 text-danger">
          {error}
        </p>
      )}

      <button
        type="submit"
        disabled={mutation.isPending}
        className="w-full rounded-lg bg-primary px-6 py-4 text-lg font-semibold text-white hover:bg-primary-dark focus:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 disabled:opacity-60"
      >
        {mutation.isPending ? 'Création…' : 'Créer mon compte'}
      </button>
      <p className="text-center text-muted">
        Déjà un compte ?{' '}
        <Link to="/connexion" className="font-semibold text-primary underline-offset-2 hover:underline">Se connecter</Link>
      </p>
    </form>
  )
}

function Created({ account }: { account: Account }) {
  return (
    <div className="space-y-4">
      <p role="status" className="rounded-lg bg-green-50 px-4 py-3 text-lg font-semibold text-success">
        ✓ Votre compte étudiant est créé, {account.firstName}.
      </p>
      <p className="text-muted">
        Identifiant de connexion : <strong className="text-ink">{account.email}</strong>
      </p>
      <Link to="/connexion" className="inline-block rounded-lg bg-primary px-6 py-3 font-semibold text-white hover:bg-primary-dark">
        Se connecter
      </Link>
    </div>
  )
}
