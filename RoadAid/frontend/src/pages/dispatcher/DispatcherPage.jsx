
import { useEffect, useState } from "react";
import { getHospitals } from "../../services/hospitalService";

function DispatcherPage() {
  const [hospitals, setHospitals] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    async function fetchHospitals() {
      try {
        const data = await getHospitals();
        setHospitals(data);
      } catch (err) {
        setError(err.message || "Failed to load hospitals.");
      } finally {
        setLoading(false);
      }
    }

    fetchHospitals();
  }, []);

  return (
    <main className="min-h-screen bg-[#F0F7FF] p-6 text-[#172554]">
      <div className="mx-auto max-w-6xl">
        <header className="mb-8">
          <h1 className="text-3xl font-bold">RoadAid Dispatcher</h1>
          <p className="mt-2 text-slate-600">
            Emergency coordination and hospital routing.
          </p>
        </header>

        <section className="rounded-xl border border-[#E2EAF5] bg-white p-6 shadow-sm">
          <div className="mb-5 flex items-center justify-between">
            <h2 className="text-xl font-semibold">Registered Hospitals</h2>
            <span className="rounded-full bg-blue-50 px-3 py-1 text-sm text-blue-700">
              {hospitals.length} hospitals
            </span>
          </div>

          {loading && (
            <p className="text-slate-500">Loading hospitals...</p>
          )}

          {error && (
            <p className="rounded-lg bg-red-50 p-4 text-red-700">
              {error}
            </p>
          )}

          {!loading && !error && hospitals.length === 0 && (
            <p className="text-slate-500">No hospitals found.</p>
          )}

          {!loading && !error && hospitals.length > 0 && (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead className="border-b border-slate-200 text-slate-500">
                  <tr>
                    <th className="px-3 py-3">Hospital</th>
                    <th className="px-3 py-3">Trauma level</th>
                    <th className="px-3 py-3">Available beds</th>
                    <th className="px-3 py-3">ER bays</th>
                    <th className="px-3 py-3">Status</th>
                  </tr>
                </thead>

                <tbody>
                  {hospitals.map((hospital) => (
                    <tr
                      key={hospital.id}
                      className="border-b border-slate-100 last:border-0"
                    >
                      <td className="px-3 py-4">
                        <p className="font-medium">{hospital.name}</p>
                        <p className="mt-1 text-xs text-slate-500">
                          {hospital.hospital_code}
                        </p>
                      </td>

                      <td className="px-3 py-4">
                        {hospital.trauma_level}
                      </td>

                      <td className="px-3 py-4">
                        {hospital.available_trauma_beds}
                      </td>

                      <td className="px-3 py-4">
                        {hospital.available_er_bays}
                      </td>

                      <td className="px-3 py-4">
                        <span
                          className={`rounded-full px-3 py-1 text-xs font-medium ${
                            hospital.is_diverted
                              ? "bg-red-50 text-red-700"
                              : "bg-green-50 text-green-700"
                          }`}
                        >
                          {hospital.is_diverted ? "Diverted" : "Available"}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>
      </div>
    </main>
  );
}

export default DispatcherPage;
