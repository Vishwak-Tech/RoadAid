import { useEffect, useState } from "react";
import { getHospitals } from "../../services/hospitalService";

function DispatcherHospitalsPage() {
  const [hospitals, setHospitals] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;

    async function loadHospitals() {
      try {
        const data = await getHospitals();
        if (active) setHospitals(Array.isArray(data) ? data : []);
      } catch (err) {
        if (active) {
          setError(err instanceof Error ? err.message : "Failed to load hospitals.");
        }
      } finally {
        if (active) setLoading(false);
      }
    }

    loadHospitals();
    return () => {
      active = false;
    };
  }, []);

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-2xl font-bold text-text-primary">Registered Hospitals</h1>
        <p className="mt-1 text-sm text-text-secondary">
          Hospital facilities and their current prototype operational status.
        </p>
      </div>

      {error && (
        <div role="alert" className="rounded-lg border border-red-200 bg-red-50 p-4 text-sm text-red-700">
          {error}
        </div>
      )}

      {loading ? (
        <div className="rounded-xl border border-border bg-white p-6 text-sm text-text-secondary">
          Loading hospitals...
        </div>
      ) : hospitals.length === 0 ? (
        <div className="rounded-xl border border-dashed border-border bg-white p-8 text-center text-sm text-text-secondary">
          No hospitals are registered.
        </div>
      ) : (
        <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
          {hospitals.map((hospital) => (
            <article key={hospital.id} className="rounded-xl border border-border bg-white p-5 shadow-sm">
              <div className="flex items-start justify-between gap-3">
                <h2 className="font-semibold text-text-primary">
                  {hospital.name || "Unnamed hospital"}
                </h2>
                <span className={`shrink-0 rounded-full px-2.5 py-1 text-xs font-medium ${
                  hospital.is_diverted
                    ? "bg-red-50 text-red-700"
                    : "bg-green-50 text-green-700"
                }`}>
                  {hospital.is_diverted ? "Diverted" : "Available"}
                </span>
              </div>

              <p className="mt-1 text-xs text-text-secondary">
                {hospital.hospital_code || "No hospital code"}
              </p>

              <dl className="mt-4 space-y-2 text-sm">
                <div className="flex justify-between gap-3">
                  <dt className="text-text-secondary">Trauma level</dt>
                  <dd className="text-right font-medium text-text-primary">
                    {hospital.trauma_level || "Unknown"}
                  </dd>
                </div>
                <div className="flex justify-between gap-3">
                  <dt className="text-text-secondary">Available trauma beds</dt>
                  <dd className="font-medium text-text-primary">
                    {hospital.available_trauma_beds ?? "Unknown"}
                  </dd>
                </div>
                <div className="flex justify-between gap-3">
                  <dt className="text-text-secondary">Available ER bays</dt>
                  <dd className="font-medium text-text-primary">
                    {hospital.available_er_bays ?? "Unknown"}
                  </dd>
                </div>
              </dl>
              <p className="mt-4 border-t border-border pt-3 text-xs text-text-secondary">
                Demo facility. Operational status and capacity are simulated.
              </p>
            </article>
          ))}
        </div>
      )}
    </div>
  );
}

export default DispatcherHospitalsPage;
