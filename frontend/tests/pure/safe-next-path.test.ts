import { safeNextPath } from '../../src/pages/login'

describe('retour après connexion (US-021)', () => {
  it("n'accepte qu'un chemin de ce site", () => {
    expect(safeNextPath('/mes-demandes?demande=4')).toBe('/mes-demandes?demande=4')
    expect(safeNextPath(null)).toBeNull()
    expect(safeNextPath('https://exemple.com')).toBeNull()
    expect(safeNextPath('//exemple.com')).toBeNull()
    expect(safeNextPath('/\\exemple.com')).toBeNull()
  })
})
