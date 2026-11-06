import { createBrowserRouter } from 'react-router-dom'
import { AgentQueuePage } from '../pages/agent-queue'
import { HomePage } from '../pages/home'
import { LoginPage } from '../pages/login'
import { MyRequestsPage } from '../pages/my-requests'
import { NewRequestPage } from '../pages/new-request'
import { RegisterPage } from '../pages/register'

export const router = createBrowserRouter([
  { path: '/', element: <HomePage /> },
  { path: '/nouvelle-demande', element: <NewRequestPage /> },
  { path: '/mes-demandes', element: <MyRequestsPage /> },
  { path: '/agent', element: <AgentQueuePage /> },
  { path: '/inscription', element: <RegisterPage /> },
  { path: '/connexion', element: <LoginPage /> },
])
