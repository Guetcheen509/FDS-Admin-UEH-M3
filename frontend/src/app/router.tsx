import { createBrowserRouter } from 'react-router-dom'
import { HomePage } from '../pages/home'
import { NewRequestPage } from '../pages/new-request'

export const router = createBrowserRouter([
  { path: '/', element: <HomePage /> },
  { path: '/nouvelle-demande', element: <NewRequestPage /> },
])
