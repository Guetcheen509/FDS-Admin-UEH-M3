import { createBrowserRouter } from 'react-router-dom'
import { AgentQueuePage } from '../pages/agent-queue'
import { HomePage } from '../pages/home'
import { MyRequestsPage } from '../pages/my-requests'
import { NewRequestPage } from '../pages/new-request'

export const router = createBrowserRouter([
  { path: '/', element: <HomePage /> },
  { path: '/nouvelle-demande', element: <NewRequestPage /> },
  { path: '/mes-demandes', element: <MyRequestsPage /> },
  { path: '/agent', element: <AgentQueuePage /> },
])
