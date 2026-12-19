import { createBrowserRouter } from "react-router-dom";

import ReporterLayout from "../layouts/ReporterLayout";
import DispatcherLayout from "../layouts/DispatcherLayout";
import HospitalLayout from "../layouts/HospitalLayout";

import ReporterPage from "../pages/reporter/ReporterPage";
import DispatcherPage from "../pages/dispatcher/DispatcherPage";
import DispatcherMapPage from "../pages/dispatcher/DispatcherMapPage";
import DispatcherIncidentsPage from "../pages/dispatcher/DispatcherIncidentsPage";
import DispatcherHospitalsPage from "../pages/dispatcher/DispatcherHospitalsPage";
import HospitalPage from "../pages/hospital/HospitalPage";

export const router = createBrowserRouter([
  {
    element: <ReporterLayout />,
    children: [
      { path: "/", element: <ReporterPage /> },
      { path: "/report", element: <ReporterPage /> },
    ],
  },
  {
    path: "/dispatcher",
    element: <DispatcherLayout />,
    children: [
      { index: true, element: <DispatcherPage /> },
      { path: "map", element: <DispatcherMapPage /> },
      { path: "incidents", element: <DispatcherIncidentsPage /> },
      { path: "hospitals", element: <DispatcherHospitalsPage /> },
    ],
  },
  {
    path: "/hospital",
    element: <HospitalLayout />,
    children: [{ index: true, element: <HospitalPage /> }],
  },
]);
