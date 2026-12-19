import { useEffect, useState } from "react";
import DispatcherMap from "../../components/maps/DispatcherMap";
import { getHospitals } from "../../services/hospitalService";
import { getIncidents } from "../../services/incidentService";

function DispatcherMapPage() {
  const [hospitals, setHospitals] = useState([]);
  const [incidents, setIncidents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;

    async function loadMapData() {
      try {
        const [hospitalData, incidentData] = await Promise.all([
          getHospitals(),
          getIncidents(),
        ]);

        if (!active) return;
        setHospitals(Array.isArray(hospitalData) ? hospitalData : []);
        setIncidents(Array.isArray(incidentData) ? incidentData : []);
      } catch (err) {
        if (active) {
          setError(err instanceof Error ? err.message : "Failed to load map data.");
        }
      } finally {
        if (active) setLoading(false);
      }
    }

    loadMapData();
    return () => {
      active = false;
    };
  }, []);

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-2xl font-bold text-text-primary">Live Map</h1>
        <p className="mt-1 text-sm text-text-secondary">
          Live incident and registered hospital locations across the RoadAid corridor.
        </p>
      </div>

      {error && (
        <div role="alert" className="rounded-lg border border-red-200 bg-red-50 p-4 text-sm text-red-700">
          {error}
        </div>
      )}

      {loading ? (
        <div className="rounded-xl border border-border bg-white p-6 text-sm text-text-secondary">
          Loading map data...
        </div>
      ) : (
        <DispatcherMap hospitals={hospitals} incidents={incidents} />
      )}
    </div>
  );
}

export default DispatcherMapPage;
