import { createBrowserRouter } from 'react-router-dom'
import { AgentQueuePage } from '../pages/agent-queue'
import { HomePage } from '../pages/home'
import { LoginPage } from '../pages/login'
import { MyRequestsPage } from '../pages/my-requests'
import { NewRequestPage } from '../pages/new-request'
import { RegisterPage } from '../pages/register'
import { RequireRole } from './RequireRole'

const STUDENT = ['etudiant']
const STAFF = ['agent', 'responsable']

export const router = createBrowserRouter([
  { path: '/', element: <HomePage /> },
  { path: '/connexion', element: <LoginPage /> },
  { path: '/inscription', element: <RegisterPage /> },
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
])
