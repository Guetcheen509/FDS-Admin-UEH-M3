/**
 * Présentation du service dans le panneau latéral bleu, pour un visiteur non connecté
 * (US-029). Langage simple : le public n'est pas technique.
 */
const STEPS = [
  'Créez votre compte étudiant.',
  'Soumettez votre demande avec votre carte d’étudiant.',
  'Recevez un numéro de ticket et suivez chaque étape ; un e-mail vous prévient à chaque changement.',
  'Retirez votre document au secrétariat, ou téléchargez-le dès qu’il est prêt.',
]

const DOCUMENT_EXAMPLES = ['Relevé de notes', 'Attestation', 'Certificat MPC-II']

export function ServiceIntro() {
  return (
    <section aria-labelledby="service-intro-title" className="space-y-6">
      <div>
        <h2 id="service-intro-title" className="text-lg font-bold">
          Vos démarches à la Faculté des Sciences
        </h2>
        <p className="mt-2 text-white/90">
          Demandez vos documents administratifs en ligne et suivez leur traitement, sans vous déplacer au secrétariat.
        </p>
      </div>

      <div>
        <h3 className="text-sm font-semibold tracking-wide text-accent uppercase">Comment ça marche</h3>
        <ol className="mt-3 space-y-3">
          {STEPS.map((step, index) => (
            <li key={step} className="flex gap-3">
              <span
                aria-hidden="true"
                className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-primary text-sm font-bold"
              >
                {index + 1}
              </span>
              <span className="text-white/90">{step}</span>
            </li>
          ))}
        </ol>
      </div>

      <div>
        <h3 className="text-sm font-semibold tracking-wide text-accent uppercase">Documents demandables</h3>
        <ul className="mt-3 space-y-1 text-white/90">
          {DOCUMENT_EXAMPLES.map((document) => (
            <li key={document}>• {document}</li>
          ))}
        </ul>
      </div>
    </section>
  )
}
