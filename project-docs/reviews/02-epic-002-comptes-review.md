---
created: 2026-11-06T18:00:00Z
updated: 2026-11-06T18:07:19Z
---

# 02 — Revue de l'epic-002 (comptes et accès)

Ce que nous croyions pendant l'epic-002, et ce que la production a démenti. Une entrée par constat, ajoutée au moment où il apparaît.

| # | Ce que nous croyions | La preuve que c'était faux | L'affirmation corrigée | Où va la règle | Statut |
|---|---|---|---|---|---|
| F1 | L'API peut envoyer ses e-mails par **SMTP Gmail** depuis Render (ADR-006 ; hypothèse de `SOLUTION_DESIGN.md` §12). | 2026-11-06, en production : deux essais de « mot de passe oublié » journalisent `email_failed` avec `error: OSError` — une erreur réseau, pas d'authentification. **L'offre gratuite de Render bloque les connexions sortantes vers les ports SMTP** (25, 465, 587). Le mot de passe d'application était correct ; aucun test local ne pouvait le voir, puisque le poste local n'a pas ce blocage. | Les e-mails partent par une **API HTTPS** (port 443) : Brevo, avec l'adresse du capitaine comme expéditeur vérifié. SMTP reste dans le code comme repli hors de Render. | `SOLUTION_DESIGN.md` ADR-013 (ADR-006 dépréciée), §4, §5, §12 | Corrigé (US-010, branche `us-010-envoi-brevo`) |
