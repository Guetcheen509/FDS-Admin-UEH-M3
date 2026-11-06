import { ApiError, getDocumentTypes, submitRequest, toSubmittedRequest } from '../../src/shared/api'

const json = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status })

describe('API des demandes', () => {
  it('traduit les types de documents du serveur', async () => {
    const fetchImpl = vi.fn(async () => json([{ id: 1, label: 'Relevé de notes', delay_days: 8, requires_study_year: true }]))
    await expect(getDocumentTypes(fetchImpl)).resolves.toEqual([
      { id: 1, label: 'Relevé de notes', delayDays: 8, requiresStudyYear: true },
    ])
    expect(fetchImpl).toHaveBeenCalledWith('http://localhost:8000/api/v1/document-types')
  })

  it('envoie la demande au format du serveur', async () => {
    const fetchImpl = vi.fn(async (_url: string, _init?: RequestInit) =>
      json({ id: 7, ticket: 'FDS-ET-20261105-001', status: 'soumise', study_year: 'MPC-II', submitted_at: '2026-11-05T17:00:00Z' }, 201),
    )
    const card = new File(['%PDF-1.4'], 'carte.pdf', { type: 'application/pdf' })
    const piece = new File(['%PDF-1.4'], 'releve.pdf', { type: 'application/pdf' })
    const created = await submitRequest(
      { documentTypeId: 1, studyYear: 'MPC-II', card, attachments: [piece] },
      fetchImpl as unknown as typeof fetch,
    )
    expect(created.ticket).toBe('FDS-ET-20261105-001')
    expect(created.submittedAt.toISOString()).toBe('2026-11-05T17:00:00.000Z')
    const init = fetchImpl.mock.calls[0][1] as RequestInit
    expect(init.method).toBe('POST')
    const form = init.body as FormData
    expect(form.get('document_type_id')).toBe('1')
    expect(form.get('study_year')).toBe('MPC-II')
    expect((form.get('card') as File).name).toBe('carte.pdf')
    expect((form.getAll('attachments') as File[]).map((f) => f.name)).toEqual(['releve.pdf'])
  })

  it("remonte le message métier de l'API", async () => {
    const fetchImpl = vi.fn(async () => json({ detail: "Précisez l'année d'études concernée par ce document." }, 422))
    const error = await submitRequest({ documentTypeId: 1, studyYear: null, card: null, attachments: [] }, fetchImpl).catch((e: unknown) => e)
    expect(error).toBeInstanceOf(ApiError)
    expect((error as ApiError).status).toBe(422)
    expect((error as ApiError).message).toBe("Précisez l'année d'études concernée par ce document.")
  })

  it('donne un message générique si le détail est illisible', async () => {
    const fetchImpl = vi.fn(async () => json({ detail: [{ msg: 'x' }] }, 422))
    await expect(submitRequest({ documentTypeId: 1, studyYear: null, card: null, attachments: [] }, fetchImpl)).rejects.toThrow(
      "Le service n'a pas pu traiter la demande",
    )
  })

  it("donne un message générique si la réponse n'est pas du JSON", async () => {
    const fetchImpl = vi.fn(async () => new Response('oups', { status: 500 }))
    await expect(getDocumentTypes(fetchImpl)).rejects.toThrow("Le service n'a pas pu traiter la demande")
  })

  it('convertit la date de soumission', () => {
    const r = toSubmittedRequest({ id: 1, ticket: 'T', status: 'soumise', study_year: null, submitted_at: '2026-11-05T00:00:00Z' })
    expect(r.submittedAt).toBeInstanceOf(Date)
  })
})
