import { createBrowserRouter } from 'react-router-dom'

import ReporterPage from '../pages/reporter/ReporterPage'
import DispatcherPage from '../pages/dispatcher/DispatcherPage'
import HospitalPage from '../pages/hospital/HospitalPage'

export const router = createBrowserRouter([
  {
    path: '/',
    element: <ReporterPage />,
  },
  {
    path: '/report',
    element: <ReporterPage />,
  },
  {
    path: '/dispatcher',
    element: <DispatcherPage />,
  },
  {
    path: '/hospital',
    element: <HospitalPage />,
  },
])