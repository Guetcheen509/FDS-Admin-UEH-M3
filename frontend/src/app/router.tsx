import { createBrowserRouter } from 'react-router-dom'
import { AgentQueuePage } from '../pages/agent-queue'
import { DashboardPage } from '../pages/dashboard'
import { StatisticsPage } from '../pages/statistics'
import { DocumentTypesPage } from '../pages/document-types'
import { HomePage } from '../pages/home'
import { LoginPage } from '../pages/login'
import { MyRequestsPage } from '../pages/my-requests'
import { NewRequestPage } from '../pages/new-request'
import { RegisterPage } from '../pages/register'
import { ForgotPasswordPage } from '../pages/forgot-password'
import { ResetPasswordPage } from '../pages/reset-password'
import { RequireRole } from './RequireRole'

const STUDENT = ['etudiant']
const STAFF = ['agent', 'responsable']
const RESPONSABLE = ['responsable']

export const router = createBrowserRouter([
  { path: '/', element: <HomePage /> },
  { path: '/connexion', element: <LoginPage /> },
  { path: '/inscription', element: <RegisterPage /> },
  { path: '/mot-de-passe-oublie', element: <ForgotPasswordPage /> },
  { path: '/reinitialiser-mot-de-passe', element: <ResetPasswordPage /> },
  {
    path: '/nouvelle-demande',
    element: (
      <RequireRole roles={STUDENT}>
        <NewRequestPage />
      </RequireRole>
    ),
  },
  {
    path: '/mes-demandes',
    element: (
      <RequireRole roles={STUDENT}>
        <MyRequestsPage />
      </RequireRole>
    ),
  },
  {
    path: '/agent',
    element: (
      <RequireRole roles={STAFF}>
        <AgentQueuePage />
      </RequireRole>
    ),
  },
  {
    path: '/tableau-de-bord',
    element: (
      <RequireRole roles={STAFF}>
        <DashboardPage />
      </RequireRole>
    ),
  },
  {
    path: '/statistiques',
    element: (
      <RequireRole roles={RESPONSABLE}>
        <StatisticsPage />
      </RequireRole>
    ),
  },
  {
    path: '/types-de-documents',
    element: (
      <RequireRole roles={RESPONSABLE}>
        <DocumentTypesPage />
      </RequireRole>
    ),
  },
])
