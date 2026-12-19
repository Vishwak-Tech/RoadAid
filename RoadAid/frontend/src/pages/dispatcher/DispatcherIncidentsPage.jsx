import { useEffect, useState } from "react";
import { getIncidents } from "../../services/incidentService";

function formatDate(value) {
  if (!value) return "Unknown";
  const date = new Date(value);
  return Number.isNaN(date.getTime())
    ? "Unknown"
    : date.toLocaleString("en-IN", { dateStyle: "medium", timeStyle: "short" });
}

function observationLabel(value) {
  if (value === true) return "Yes";
  if (value === false) return "No";
  return "Unknown";
}

function DispatcherIncidentsPage() {
  const [incidents, setIncidents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;

    async function loadIncidents() {
      try {
        const data = await getIncidents();
        if (active) setIncidents(Array.isArray(data) ? data : []);
      } catch (err) {
        if (active) {
          setError(err instanceof Error ? err.message : "Failed to load incidents.");
        }
      } finally {
        if (active) setLoading(false);
      }
    }

    loadIncidents();
    return () => {
      active = false;
    };
  }, []);

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-text-primary">Incidents</h1>
          <p className="mt-1 text-sm text-text-secondary">
            Emergency reports received by RoadAid.
          </p>
        </div>
        {!loading && (
          <span className="rounded-full bg-primary-light px-3 py-1 text-sm font-medium text-primary">
            {incidents.length} reports
          </span>
        )}
      </div>

      {error && (
        <div role="alert" className="rounded-lg border border-red-200 bg-red-50 p-4 text-sm text-red-700">
          {error}
        </div>
      )}

      {loading ? (
        <div className="rounded-xl border border-border bg-white p-6 text-sm text-text-secondary">
          Loading incidents...
        </div>
      ) : incidents.length === 0 ? (
        <div className="rounded-xl border border-dashed border-border bg-white p-8 text-center text-sm text-text-secondary">
          No incidents have been reported.
        </div>
      ) : (
        <div className="space-y-3">
          {incidents.map((incident) => (
            <article key={incident.id} className="rounded-xl border border-border bg-white p-5 shadow-sm">
              <div className="flex flex-wrap items-start justify-between gap-2">
                <div>
                  <h2 className="font-semibold text-text-primary">
                    {incident.incident_code || `Incident #${incident.id}`}
                  </h2>
                  <p className="mt-1 text-xs text-text-secondary">
                    Reported: {formatDate(incident.created_at)}
                  </p>
                </div>
                <span className="rounded-full bg-amber-50 px-3 py-1 text-xs font-medium text-amber-700">
                  {incident.status || "Status unknown"}
                </span>
              </div>

              <dl className="mt-4 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
                <div>
                  <dt className="text-xs text-text-secondary">Conscious</dt>
                  <dd className="mt-1 text-sm font-medium text-text-primary">
                    {observationLabel(incident.conscious)}
                  </dd>
                </div>
                <div>
                  <dt className="text-xs text-text-secondary">Breathing</dt>
                  <dd className="mt-1 text-sm font-medium text-text-primary">
                    {observationLabel(incident.breathing)}
                  </dd>
                </div>
                <div>
                  <dt className="text-xs text-text-secondary">Heavy bleeding</dt>
                  <dd className="mt-1 text-sm font-medium text-text-primary">
                    {observationLabel(incident.heavy_bleeding)}
                  </dd>
                </div>
                <div>
                  <dt className="text-xs text-text-secondary">Suspected head injury</dt>
                  <dd className="mt-1 text-sm font-medium text-text-primary">
                    {observationLabel(incident.suspected_head_injury)}
                  </dd>
                </div>
              </dl>

              <p className="mt-4 border-t border-border pt-3 text-xs text-text-secondary">
                Location: {incident.latitude ?? "Unknown"}, {incident.longitude ?? "Unknown"}
              </p>
            </article>
          ))}
        </div>
      )}
    </div>
  );
}

export default DispatcherIncidentsPage;
