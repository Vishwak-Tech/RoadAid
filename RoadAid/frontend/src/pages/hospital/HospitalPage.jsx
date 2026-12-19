import { useCallback, useEffect, useMemo, useState } from "react";
import {
  Activity,
  BedDouble,
  Hospital,
  RefreshCw,
  Users,
} from "lucide-react";
import {
  getHospitals,
  getHospitalCases,
  updateHospitalCaseDecision,
} from "../../services/hospitalService";
import { getIncidents } from "../../services/incidentService";
import { useDispatcherWebSocket } from "../../hooks/useDispatcherWebSocket";

function formatDate(value) {
  if (!value) return "Unknown";
  const date = new Date(value);
  return Number.isNaN(date.getTime())
    ? "Unknown"
    : date.toLocaleString("en-IN", {
        dateStyle: "medium",
        timeStyle: "short",
      });
}

function observationLabel(value) {
  if (value === true) return "Yes";
  if (value === false) return "No";
  return "Unknown";
}

function statusClasses(status) {
  if (status === "ACCEPTED") return "bg-green-50 text-green-700";
  if (status === "DIVERTED") return "bg-red-50 text-red-700";
  return "bg-amber-50 text-amber-700";
}

function HospitalPage() {
  const [hospitals, setHospitals] = useState([]);
  const [selectedHospitalId, setSelectedHospitalId] = useState("");
  const [cases, setCases] = useState([]);
  const [incidents, setIncidents] = useState([]);
  const [loadingHospitals, setLoadingHospitals] = useState(true);
  const [loadingCases, setLoadingCases] = useState(false);
  const [error, setError] = useState("");
  const [actionError, setActionError] = useState("");
  const [actionMessage, setActionMessage] = useState("");
  const [processingCaseId, setProcessingCaseId] = useState(null);
  const [refreshing, setRefreshing] = useState(false);

  const selectedHospital = hospitals.find(
    (hospital) => String(hospital.id) === selectedHospitalId
  );

  const loadCases = useCallback(async (hospitalId, showLoader = true) => {
    if (!hospitalId) return;

    if (showLoader) setLoadingCases(true);
    setError("");

    try {
      const [caseData, incidentData] = await Promise.all([
        getHospitalCases(hospitalId),
        getIncidents(),
      ]);

      setCases(Array.isArray(caseData) ? caseData : []);
      setIncidents(Array.isArray(incidentData) ? incidentData : []);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Unable to load hospital cases."
      );
    } finally {
      if (showLoader) setLoadingCases(false);
    }
  }, []);

  useEffect(() => {
    let active = true;

    async function loadHospitals() {
      try {
        const data = await getHospitals();

        if (!active) return;

        const hospitalList = Array.isArray(data) ? data : [];
        setHospitals(hospitalList);

        if (hospitalList.length > 0) {
          setSelectedHospitalId(String(hospitalList[0].id));
        }
      } catch (err) {
        if (active) {
          setError(
            err instanceof Error ? err.message : "Unable to load hospitals."
          );
        }
      } finally {
        if (active) setLoadingHospitals(false);
      }
    }

    loadHospitals();

    return () => {
      active = false;
    };
  }, []);

  useEffect(() => {
    if (!selectedHospitalId) return;

    let active = true;

    async function fetchSelectedHospitalCases() {
      try {
        const [caseData, incidentData] = await Promise.all([
          getHospitalCases(selectedHospitalId),
          getIncidents(),
        ]);

        if (!active) return;

        setCases(Array.isArray(caseData) ? caseData : []);
        setIncidents(Array.isArray(incidentData) ? incidentData : []);
        setError("");
      } catch (err) {
        if (active) {
          setError(
            err instanceof Error ? err.message : "Unable to load hospital cases."
          );
        }
      } finally {
        if (active) setLoadingCases(false);
      }
    }

    fetchSelectedHospitalCases();

    return () => {
      active = false;
    };
  }, [selectedHospitalId]);

  const handleWebSocketEvent = useCallback(
    (event) => {
      if (
        Number(event?.hospital_id) === Number(selectedHospitalId) &&
        String(event?.event || "").startsWith("HOSPITAL_CASE_")
      ) {
        loadCases(selectedHospitalId, false);
      }
    },
    [selectedHospitalId, loadCases]
  );

  const connectionStatus = useDispatcherWebSocket(handleWebSocketEvent);

  const incidentById = useMemo(
    () => new Map(incidents.map((incident) => [incident.id, incident])),
    [incidents]
  );

  const enrichedCases = useMemo(
    () =>
      cases.map((hospitalCase) => ({
        ...hospitalCase,
        incident: incidentById.get(hospitalCase.incident_id) || null,
      })),
    [cases, incidentById]
  );

  const counts = useMemo(
    () => ({
      pending: cases.filter((item) => item.status === "PENDING").length,
      accepted: cases.filter((item) => item.status === "ACCEPTED").length,
      diverted: cases.filter((item) => item.status === "DIVERTED").length,
    }),
    [cases]
  );

  async function handleDecision(caseId, decision) {
    if (!selectedHospitalId || processingCaseId !== null) return;

    setProcessingCaseId(caseId);
    setActionError("");
    setActionMessage("");

    try {
      await updateHospitalCaseDecision(
        selectedHospitalId,
        caseId,
        decision
      );

      setActionMessage(
        decision === "ACCEPTED"
          ? "Case accepted successfully."
          : "Case marked as diverted successfully."
      );

      await loadCases(selectedHospitalId, false);
    } catch (err) {
      setActionError(
        err instanceof Error ? err.message : "Unable to update case decision."
      );

      // Refresh in case another dispatcher or hospital session already decided it.
      await loadCases(selectedHospitalId, false);
    } finally {
      setProcessingCaseId(null);
    }
  }

  async function handleRefresh() {
    if (!selectedHospitalId) return;
    setRefreshing(true);
    await loadCases(selectedHospitalId, false);
    setRefreshing(false);
  }

  if (loadingHospitals) {
    return (
      <p className="text-sm text-text-secondary">
        Loading registered hospitals...
      </p>
    );
  }

  if (hospitals.length === 0 && !error) {
    return (
      <div className="rounded-xl border border-border bg-white p-8 text-center">
        <Hospital className="mx-auto text-text-secondary" size={32} />
        <h2 className="mt-3 font-semibold text-text-primary">
          No hospitals registered
        </h2>
        <p className="mt-1 text-sm text-text-secondary">
          Register a hospital before accessing the intake dashboard.
        </p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-text-primary">
            Hospital Dashboard
          </h1>
          <p className="mt-1 text-sm text-text-secondary">
            Emergency intake and trauma response management.
          </p>
        </div>

        <div className="flex items-center gap-2 rounded-full bg-slate-100 px-3 py-1.5 text-xs text-text-secondary">
          <span
            className={`h-2 w-2 rounded-full ${
              connectionStatus === "CONNECTED"
                ? "bg-green-500"
                : "bg-amber-500"
            }`}
          />
          Live updates {connectionStatus === "CONNECTED" ? "connected" : "reconnecting"}
        </div>
      </div>

      {error && (
        <div role="alert" className="rounded-lg border border-red-200 bg-red-50 p-4 text-sm text-red-700">
          {error}
        </div>
      )}

      <section className="rounded-xl border border-blue-200 bg-blue-50 p-5">
        <label
          htmlFor="hospital-selector"
          className="block text-sm font-semibold text-text-primary"
        >
          Demo Hospital Selection
        </label>
        <select
          id="hospital-selector"
          value={selectedHospitalId}
          onChange={(event) => {
            setActionError("");
            setActionMessage("");
            setSelectedHospitalId(event.target.value);
          }}
          className="mt-2 w-full rounded-lg border border-border bg-white px-3 py-3 text-sm text-text-primary outline-none focus:border-blue-500 md:max-w-xl"
        >
          {hospitals.map((hospital) => (
            <option key={hospital.id} value={String(hospital.id)}>
              {hospital.name} ({hospital.hospital_code})
            </option>
          ))}
        </select>
        <p className="mt-2 text-xs text-text-secondary">
          Prototype selection only. This does not authenticate hospital staff.
        </p>
      </section>

      {selectedHospital && (
        <>
          <section className="rounded-xl border border-border bg-white p-5 shadow-sm">
            <div className="flex flex-wrap items-start justify-between gap-3">
              <div>
                <div className="flex items-center gap-2">
                  <Hospital size={20} className="text-primary" />
                  <h2 className="text-lg font-semibold text-text-primary">
                    {selectedHospital.name}
                  </h2>
                </div>
                <p className="mt-2 text-sm text-text-secondary">
                  {selectedHospital.hospital_code} · {selectedHospital.trauma_level}
                </p>
              </div>
              <span
                className={`rounded-full px-3 py-1 text-xs font-medium ${
                  selectedHospital.is_diverted
                    ? "bg-red-50 text-red-700"
                    : "bg-green-50 text-green-700"
                }`}
              >
                {selectedHospital.is_diverted ? "Diverted" : "Available"}
              </span>
            </div>

            <div className="mt-4 grid gap-3 sm:grid-cols-2">
              <div className="rounded-lg bg-slate-50 p-3">
                <div className="flex items-center gap-2 text-xs text-text-secondary">
                  <BedDouble size={16} />
                  Available trauma beds
                </div>
                <p className="mt-1 text-2xl font-bold text-text-primary">
                  {selectedHospital.available_trauma_beds ?? "—"}
                </p>
              </div>
              <div className="rounded-lg bg-slate-50 p-3">
                <div className="flex items-center gap-2 text-xs text-text-secondary">
                  <Activity size={16} />
                  Available ER bays
                </div>
                <p className="mt-1 text-2xl font-bold text-text-primary">
                  {selectedHospital.available_er_bays ?? "—"}
                </p>
              </div>
            </div>
            <p className="mt-3 text-xs text-text-secondary">
              Capacity and operational status are simulated prototype data.
            </p>
          </section>

          <section className="grid gap-3 sm:grid-cols-3">
            {[
              { label: "Pending cases", value: counts.pending, style: "text-amber-700", icon: Activity },
              { label: "Accepted cases", value: counts.accepted, style: "text-green-700", icon: Users },
              { label: "Diverted cases", value: counts.diverted, style: "text-red-700", icon: Hospital },
            ].map(({ label, value, style, icon: Icon }) => (
              <div key={label} className="rounded-xl border border-border bg-white p-4 shadow-sm">
                <div className={`flex items-center gap-2 text-sm ${style}`}>
                  <Icon size={17} />
                  {label}
                </div>
                <p className="mt-2 text-3xl font-bold text-text-primary">{value}</p>
              </div>
            ))}
          </section>

          <section className="space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <h2 className="text-xl font-semibold text-text-primary">
                  Incoming Emergency Cases
                </h2>
                <p className="mt-1 text-sm text-text-secondary">
                  Cases assigned to the selected hospital.
                </p>
              </div>
              <button
                type="button"
                onClick={handleRefresh}
                disabled={refreshing || loadingCases}
                className="inline-flex items-center gap-2 rounded-lg border border-border bg-white px-3 py-2 text-sm font-medium text-text-primary hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-60"
              >
                <RefreshCw size={15} className={refreshing ? "animate-spin" : ""} />
                Refresh
              </button>
            </div>

            {actionMessage && (
              <div role="status" className="rounded-lg border border-green-200 bg-green-50 p-3 text-sm text-green-700">
                {actionMessage}
              </div>
            )}
            {actionError && (
              <div role="alert" className="rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700">
                {actionError}
              </div>
            )}

            {loadingCases ? (
              <div className="rounded-xl border border-border bg-white p-6 text-sm text-text-secondary">
                Loading hospital cases...
              </div>
            ) : enrichedCases.length === 0 ? (
              <div className="rounded-xl border border-dashed border-border bg-white p-8 text-center">
                <Hospital className="mx-auto text-text-secondary" size={28} />
                <p className="mt-3 font-medium text-text-primary">
                  No cases assigned
                </p>
                <p className="mt-1 text-sm text-text-secondary">
                  New cases assigned by the dispatcher will appear here.
                </p>
              </div>
            ) : (
              <div className="space-y-3">
                {enrichedCases.map(({ id, incident_id, case_role, status, created_at, incident }) => (
                  <article key={id} className="rounded-xl border border-border bg-white p-5 shadow-sm">
                    <div className="flex flex-wrap items-start justify-between gap-3">
                      <div>
                        <h3 className="font-semibold text-text-primary">
                          {incident?.incident_code || `Incident #${incident_id}`}
                        </h3>
                        <p className="mt-1 text-xs text-text-secondary">
                          Hospital case #{id} · {case_role.replaceAll("_", " ")}
                        </p>
                        <p className="mt-1 text-xs text-text-secondary">
                          Assigned: {formatDate(created_at)}
                        </p>
                      </div>
                      <span className={`rounded-full px-3 py-1 text-xs font-semibold ${statusClasses(status)}`}>
                        {status}
                      </span>
                    </div>

                    {incident ? (
                      <>
                        <div className="mt-4 grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
                          {[
                            ["Conscious", observationLabel(incident.conscious)],
                            ["Breathing", observationLabel(incident.breathing)],
                            ["Dispatcher breathing confirmation", observationLabel(incident.breathing_confirmed)],
                            ["Heavy bleeding", observationLabel(incident.heavy_bleeding)],
                            ["Suspected head injury", observationLabel(incident.suspected_head_injury)],
                            ["Patient count", incident.patient_count ?? "Unknown"],
                          ].map(([label, value]) => (
                            <div key={label} className="rounded-lg bg-slate-50 p-3">
                              <p className="text-xs text-text-secondary">{label}</p>
                              <p className="mt-1 text-sm font-semibold text-text-primary">{value}</p>
                            </div>
                          ))}
                        </div>
                        {incident.description && (
                          <p className="mt-3 rounded-lg bg-slate-50 p-3 text-sm text-text-secondary">
                            {incident.description}
                          </p>
                        )}
                        <p className="mt-3 text-xs text-text-secondary">
                          Location: {incident.latitude}, {incident.longitude}
                        </p>
                      </>
                    ) : (
                      <p className="mt-4 rounded-lg bg-amber-50 p-3 text-sm text-amber-800">
                        Incident details are currently unavailable for this case.
                      </p>
                    )}

                    {status === "PENDING" && (
                      <div className="mt-4 flex flex-wrap gap-2 border-t border-border pt-4">
                        <button
                          type="button"
                          onClick={() => handleDecision(id, "ACCEPTED")}
                          disabled={processingCaseId !== null}
                          className="rounded-lg bg-green-600 px-4 py-2 text-sm font-semibold text-white hover:bg-green-700 disabled:cursor-not-allowed disabled:opacity-60"
                        >
                          {processingCaseId === id ? "Updating..." : "Accept case"}
                        </button>
                        <button
                          type="button"
                          onClick={() => handleDecision(id, "DIVERTED")}
                          disabled={processingCaseId !== null}
                          className="rounded-lg border border-red-200 bg-white px-4 py-2 text-sm font-semibold text-red-700 hover:bg-red-50 disabled:cursor-not-allowed disabled:opacity-60"
                        >
                          Divert case
                        </button>
                      </div>
                    )}
                  </article>
                ))}
              </div>
            )}
          </section>
        </>
      )}
    </div>
  );
}

export default HospitalPage;
