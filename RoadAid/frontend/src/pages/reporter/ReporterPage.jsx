
import { useState } from "react";
import { createIncident } from "../../services/incidentService";
import { evaluateRoute } from "../../services/routingService";
import RoutingRecommendation from "../../components/ui/RoutingRecommendation";

const initialForm = {
  latitude: "",
  longitude: "",
  conscious: "",
  breathing: "",
  heavy_bleeding: "",
  suspected_head_injury: "",
  description: "",
};

const observations = [
  { name: "conscious", label: "Is the person conscious?" },
  { name: "breathing", label: "Is the person breathing?" },
  { name: "heavy_bleeding", label: "Is there heavy bleeding?" },
  {
    name: "suspected_head_injury",
    label: "Is a head injury suspected?",
  },
];

function toBoolean(value) {
  if (value === "true") return true;
  if (value === "false") return false;
  return null;
}

function ReporterPage() {
  const [form, setForm] = useState(initialForm);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState(null);

  const [routing, setRouting] = useState(null);
  const [routingLoading, setRoutingLoading] = useState(false);
  const [routingError, setRoutingError] = useState("");

  function handleChange(event) {
    const { name, value } = event.target;

    setForm((previous) => ({
      ...previous,
      [name]: value,
    }));
  }

  function useCurrentLocation() {
    if (!navigator.geolocation) {
      setError("Geolocation is not supported by this browser.");
      return;
    }

    navigator.geolocation.getCurrentPosition(
      ({ coords }) => {
        setForm((previous) => ({
          ...previous,
          latitude: coords.latitude.toFixed(6),
          longitude: coords.longitude.toFixed(6),
        }));
        setError("");
      },
      () => {
        setError("Unable to retrieve location. Enter coordinates manually.");
      },
      {
        enableHighAccuracy: true,
        timeout: 10000,
      },
    );
  }

  async function handleSubmit(event) {
    event.preventDefault();

    setError("");
    setSuccess(null);
    setRouting(null);
    setRoutingError("");

    const latitude = Number(form.latitude);
    const longitude = Number(form.longitude);

    if (
      form.latitude.trim() === "" ||
      form.longitude.trim() === "" ||
      !Number.isFinite(latitude) ||
      !Number.isFinite(longitude) ||
      latitude < -90 ||
      latitude > 90 ||
      longitude < -180 ||
      longitude > 180
    ) {
      setError("Enter valid latitude and longitude coordinates.");
      return;
    }

    const incidentData = {
      latitude,
      longitude,
      conscious: toBoolean(form.conscious),
      breathing: toBoolean(form.breathing),
      heavy_bleeding: toBoolean(form.heavy_bleeding),
      suspected_head_injury: toBoolean(form.suspected_head_injury),
      patient_count: 1,
      description: form.description.trim() || null,
    };

    try {
      setLoading(true);

      const incident = await createIncident(incidentData);

      setSuccess(incident);
      setForm({ ...initialForm });

      setRoutingLoading(true);

      try {
        const recommendation = await evaluateRoute(incident.id);
        setRouting(recommendation);
      } catch (err) {
        setRoutingError(
          err.message || "Incident created, but route evaluation failed.",
        );
      } finally {
        setRoutingLoading(false);
      }
    } catch (err) {
      setError(err.message || "Failed to submit incident.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="min-h-screen bg-[#F0F7FF] px-4 py-8 text-[#172554]">
      <div className="mx-auto max-w-3xl">
        <header className="mb-8">
          <h1 className="text-3xl font-bold">RoadAid Reporter</h1>
          <p className="mt-2 text-slate-600">
            Report a road accident and request emergency assistance.
          </p>
        </header>

        {success && (
          <div
            role="status"
            className="mb-6 rounded-xl border border-green-200 bg-green-50 p-5 text-green-800"
          >
            <h2 className="font-semibold">
              Incident reported successfully
            </h2>
            <p className="mt-2 text-sm">
              Incident ID: <strong>{success.incident_code}</strong>
            </p>
            <p className="mt-1 text-sm">Database ID: {success.id}</p>
            <p className="mt-1 text-sm">Status: {success.status}</p>
          </div>
        )}

        {routingLoading && (
          <div
            role="status"
            className="mb-6 rounded-xl border border-blue-200 bg-blue-50 p-5 text-blue-800"
          >
            Evaluating hospital capabilities and calculating a route...
          </div>
        )}

        {routingError && (
          <div
            role="alert"
            className="mb-6 rounded-xl border border-amber-200 bg-amber-50 p-5 text-amber-800"
          >
            <h2 className="font-semibold">
              Incident recorded, route evaluation failed
            </h2>
            <p className="mt-2 text-sm">{routingError}</p>
          </div>
        )}

        {routing && (
          <div className="mb-6">
            <RoutingRecommendation evaluation={routing} />
          </div>
        )}

        <form
          onSubmit={handleSubmit}
          className="space-y-6 rounded-xl border border-[#E2EAF5] bg-white p-6 shadow-sm"
        >
          <section>
            <h2 className="text-lg font-semibold">Crash location</h2>
            <p className="mt-1 text-sm text-slate-500">
              Provide the location of the incident.
            </p>

            <button
              type="button"
              onClick={useCurrentLocation}
              className="mt-4 rounded-lg border border-blue-200 bg-blue-50 px-4 py-2 text-sm font-medium text-blue-700 hover:bg-blue-100"
            >
              Use my current location
            </button>

            <div className="mt-4 grid gap-4 sm:grid-cols-2">
              <label className="block text-sm font-medium">
                Latitude
                <input
                  type="number"
                  name="latitude"
                  step="any"
                  min="-90"
                  max="90"
                  required
                  value={form.latitude}
                  onChange={handleChange}
                  placeholder="e.g. 16.700000"
                  className="mt-2 w-full rounded-lg border border-slate-300 px-3 py-3 outline-none focus:border-blue-500"
                />
              </label>

              <label className="block text-sm font-medium">
                Longitude
                <input
                  type="number"
                  name="longitude"
                  step="any"
                  min="-180"
                  max="180"
                  required
                  value={form.longitude}
                  onChange={handleChange}
                  placeholder="e.g. 78.520000"
                  className="mt-2 w-full rounded-lg border border-slate-300 px-3 py-3 outline-none focus:border-blue-500"
                />
              </label>
            </div>
          </section>

          <div className="border-t border-slate-100" />

          <section>
            <h2 className="text-lg font-semibold">Patient observations</h2>
            <p className="mt-1 text-sm text-slate-500">
              Select Yes, No or Unknown. Do not guess if an observation
              cannot be confirmed.
            </p>

            <div className="mt-4 space-y-5">
              {observations.map((observation) => (
                <label
                  key={observation.name}
                  className="block text-sm font-medium"
                >
                  {observation.label}

                  <select
                    name={observation.name}
                    value={form[observation.name]}
                    onChange={handleChange}
                    className="mt-2 w-full rounded-lg border border-slate-300 bg-white px-3 py-3 outline-none focus:border-blue-500"
                  >
                    <option value="">Unknown / Not confirmed</option>
                    <option value="true">Yes</option>
                    <option value="false">No</option>
                  </select>
                </label>
              ))}
            </div>
          </section>

          <div className="border-t border-slate-100" />

          <section>
            <h2 className="text-lg font-semibold">
              Additional information
            </h2>

            <label className="mt-4 block text-sm font-medium">
              Description (optional)
              <textarea
                name="description"
                value={form.description}
                onChange={handleChange}
                maxLength={2000}
                rows={4}
                placeholder="Describe the incident or provide additional observations..."
                className="mt-2 w-full resize-y rounded-lg border border-slate-300 px-3 py-3 outline-none focus:border-blue-500"
              />
            </label>
          </section>

          {error && (
            <div
              role="alert"
              className="rounded-lg border border-red-200 bg-red-50 p-4 text-sm text-red-700"
            >
              {error}
            </div>
          )}

          <button
            type="submit"
            disabled={loading || routingLoading}
            className="w-full rounded-lg bg-blue-600 px-5 py-3 font-semibold text-white transition hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-60"
          >
            {loading
              ? "Submitting incident..."
              : routingLoading
                ? "Evaluating route..."
                : "Submit incident report"}
          </button>
        </form>

        <p className="mt-4 text-center text-xs text-slate-500">
          This prototype records observations for dispatcher review. It does
          not provide medical diagnosis or automatically dispatch responders.
        </p>
      </div>
    </main>
  );
}

export default ReporterPage;
