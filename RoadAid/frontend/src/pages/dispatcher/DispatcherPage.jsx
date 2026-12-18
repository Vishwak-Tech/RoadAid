
import { useEffect, useState } from "react";

import { getHospitals } from "../../services/hospitalService";
import {
  getIncidents,
  confirmIncidentBreathing,
} from "../../services/incidentService";
import {
  evaluateRoute,
  submitDispatchApproval,
  getDispatchApprovalStatus,
} from "../../services/routingService";

import DispatcherMap from "../../components/maps/DispatcherMap";
import RoutingRecommendation from "../../components/ui/RoutingRecommendation";
import { useDispatcherWebSocket } from "../../hooks/useDispatcherWebSocket";

function formatDate(value) {
  if (!value) return "Unknown";

  const date = new Date(value);

  if (Number.isNaN(date.getTime())) return "Unknown";

  return date.toLocaleString("en-IN", {
    dateStyle: "medium",
    timeStyle: "short",
  });
}

function observationLabel(value) {
  if (value === true) return "Yes";
  if (value === false) return "No";
  return "Unknown";
}

function approvalStatusLabel(status) {
  if (status === "APPROVED") return "Approved";
  if (status === "REJECTED") return "Rejected";
  return "Pending review";
}

function DispatcherPage() {
  const [hospitals, setHospitals] = useState([]);
  const [incidents, setIncidents] = useState([]);

  const [selectedIncidentId, setSelectedIncidentId] = useState(null);

  const [hospitalLoading, setHospitalLoading] = useState(true);
  const [incidentLoading, setIncidentLoading] = useState(true);

  const [hospitalError, setHospitalError] = useState("");
  const [incidentError, setIncidentError] = useState("");

  const [routingState, setRoutingState] = useState({
    incidentId: null,
    result: null,
    error: "",
    loading: false,
  });

  const [routingRevision, setRoutingRevision] = useState(0);

  const [confirmationLoading, setConfirmationLoading] = useState(false);
  const [confirmationError, setConfirmationError] = useState("");
  const [confirmationSuccess, setConfirmationSuccess] = useState("");

  const [approvalState, setApprovalState] = useState({
    incidentId: null,
    fingerprint: null,
    status: "PENDING_REVIEW",
    approval: null,
    loading: false,
    error: "",
  });

  const [approvalRemarks, setApprovalRemarks] = useState("");
  const [approvalSubmitting, setApprovalSubmitting] = useState(false);
  const [approvalError, setApprovalError] = useState("");
  const [approvalSuccess, setApprovalSuccess] = useState("");
  const [liveEvent, setLiveEvent] = useState(null);

  async function handleWebSocketEvent(event) {
    if (
      !["HOSPITAL_CASE_ACCEPTED", "HOSPITAL_CASE_DIVERTED"].includes(
        event.event,
      )
    ) {
      return;
    }

    setLiveEvent({
      ...event,
      receivedAt: new Date().toISOString(),
    });

    try {
      const [updatedHospitals, updatedIncidents] = await Promise.all([
        getHospitals(),
        getIncidents(),
      ]);

      setHospitals(updatedHospitals);
      setIncidents(updatedIncidents);
      setHospitalError("");
      setIncidentError("");
    } catch (error) {
      console.error("Failed to refresh dashboard after live event:", error);
    }
  }

  const connectionStatus = useDispatcherWebSocket(handleWebSocketEvent);

  const selectedIncident = incidents.find(
    (incident) => incident.id === selectedIncidentId,
  );

  const routing =
    routingState.incidentId === selectedIncidentId
      ? routingState.result
      : null;

  const routingLoading =
    routingState.incidentId === selectedIncidentId &&
    routingState.loading;

  const routingError =
    routingState.incidentId === selectedIncidentId
      ? routingState.error
      : "";

  const approvalMatchesCurrentRoute =
    approvalState.incidentId === selectedIncidentId &&
    approvalState.fingerprint === routing?.evaluation_fingerprint;

  const approvalStatus = approvalMatchesCurrentRoute
    ? approvalState.status
    : "PENDING_REVIEW";

  const approvalLoading =
    approvalMatchesCurrentRoute && approvalState.loading;

  const approvalRecord = approvalMatchesCurrentRoute
    ? approvalState.approval
    : null;

  const approvalStatusError =
    approvalMatchesCurrentRoute ? approvalState.error : "";

  const routeDecision =
    routing?.route?.decision || routing?.trigger?.decision || "";

  const isEscalation = routeDecision.startsWith("ESCALATE_");

  const hasDefinitiveDestination = Boolean(
    routing?.route?.destination_hospital_id ??
      routing?.route?.leg_2?.destination_hospital_id,
  );

  const canSubmitApproval =
    Boolean(routing?.evaluation_fingerprint) &&
    approvalMatchesCurrentRoute &&
    approvalStatus === "PENDING_REVIEW" &&
    !approvalStatusError &&
    !isEscalation &&
    hasDefinitiveDestination &&
    !routingLoading &&
    !approvalLoading &&
    !approvalSubmitting;

  useEffect(() => {
    async function fetchDashboardData() {
      try {
        const data = await getHospitals();
        setHospitals(data);
      } catch (err) {
        setHospitalError(err.message || "Failed to load hospitals.");
      } finally {
        setHospitalLoading(false);
      }

      try {
        const data = await getIncidents();

        setIncidents(data);

        if (data.length > 0) {
          setSelectedIncidentId(data[0].id);
        }
      } catch (err) {
        setIncidentError(err.message || "Failed to load incidents.");
      } finally {
        setIncidentLoading(false);
      }
    }

    fetchDashboardData();
  }, []);

  // Evaluate the selected incident.
  useEffect(() => {
    if (selectedIncidentId == null) return;

    let cancelled = false;

    async function fetchRouting() {
      setRoutingState({
        incidentId: selectedIncidentId,
        result: null,
        error: "",
        loading: true,
      });

      try {
        const result = await evaluateRoute(selectedIncidentId);

        if (!cancelled) {
          setRoutingState({
            incidentId: selectedIncidentId,
            result,
            error: "",
            loading: false,
          });
        }
      } catch (err) {
        if (!cancelled) {
          setRoutingState({
            incidentId: selectedIncidentId,
            result: null,
            error:
              err.message || "Failed to evaluate routing recommendation.",
            loading: false,
          });
        }
      }
    }

    fetchRouting();

    return () => {
      cancelled = true;
    };
  }, [selectedIncidentId, incidents, routingRevision]);

  // Retrieve approval status for the exact current fingerprint.
  useEffect(() => {
    const fingerprint = routing?.evaluation_fingerprint;

    if (!selectedIncidentId || !fingerprint) return;

    let cancelled = false;

    async function fetchApprovalStatus() {
      setApprovalState({
        incidentId: selectedIncidentId,
        fingerprint,
        status: "PENDING_REVIEW",
        approval: null,
        loading: true,
        error: "",
      });

      try {
        const result = await getDispatchApprovalStatus(
          selectedIncidentId,
        );

        if (cancelled) return;

        // Ensure the status endpoint evaluated the same recommendation.
        if (result.evaluation_fingerprint !== fingerprint) {
          setApprovalState({
            incidentId: selectedIncidentId,
            fingerprint,
            status: "PENDING_REVIEW",
            approval: null,
            loading: false,
            error:
              "The recommendation changed while checking approval status. Refresh the evaluation.",
          });

          return;
        }

        setApprovalState({
          incidentId: selectedIncidentId,
          fingerprint,
          status: result.status,
          approval: result.approval,
          loading: false,
          error: "",
        });
      } catch (err) {
        if (!cancelled) {
          setApprovalState({
            incidentId: selectedIncidentId,
            fingerprint,
            status: "PENDING_REVIEW",
            approval: null,
            loading: false,
            error:
              err.message || "Failed to retrieve approval status.",
          });
        }
      }
    }

    fetchApprovalStatus();

    return () => {
      cancelled = true;
    };
  }, [selectedIncidentId, routing]);

  async function handleBreathingConfirmation(value) {
    if (!selectedIncident || confirmationLoading) return;

    setConfirmationLoading(true);
    setConfirmationError("");
    setConfirmationSuccess("");

    try {
      const updatedIncident = await confirmIncidentBreathing(
        selectedIncident.id,
        value,
      );

      setIncidents((currentIncidents) =>
        currentIncidents.map((incident) =>
          incident.id === updatedIncident.id
            ? updatedIncident
            : incident,
        ),
      );

      setConfirmationSuccess(
        `Breathing confirmed as ${observationLabel(value)}. Routing is being re-evaluated.`,
      );
    } catch (err) {
      setConfirmationError(
        err.message || "Failed to confirm breathing observation.",
      );
    } finally {
      setConfirmationLoading(false);
    }
  }

  async function handleDispatchDecision(decision) {
    if (
      !selectedIncident ||
      !routing?.evaluation_fingerprint ||
      !canSubmitApproval
    ) {
      return;
    }

    setApprovalSubmitting(true);
    setApprovalError("");
    setApprovalSuccess("");

    try {
      const result = await submitDispatchApproval({
        incidentId: selectedIncident.id,
        evaluationFingerprint: routing.evaluation_fingerprint,
        decision,
        remarks: approvalRemarks.trim(),
      });

      setApprovalState({
        incidentId: selectedIncident.id,
        fingerprint: routing.evaluation_fingerprint,
        status: result.decision,
        approval: result,
        loading: false,
        error: "",
      });

      setApprovalSuccess(
        `Routing recommendation ${decision.toLowerCase()} successfully.`,
      );

      setApprovalRemarks("");
    } catch (err) {
      const message = err.message || "Failed to submit dispatcher decision.";

      setApprovalError(message);

      // A stale fingerprint requires a new routing evaluation.
      if (
        err.status === 409 ||
        err.statusCode === 409 ||
        message.includes("409")
      ) {
        setApprovalError(
          "The recommendation has changed. A fresh evaluation is being requested. Review it again before submitting a decision.",
        );

        setApprovalState({
          incidentId: selectedIncident.id,
          fingerprint: null,
          status: "PENDING_REVIEW",
          approval: null,
          loading: false,
          error: "",
        });

        setRoutingRevision((current) => current + 1);
      }
    } finally {
      setApprovalSubmitting(false);
    }
  }

  function handleSelectIncident(incidentId) {
    setSelectedIncidentId(incidentId);

    setConfirmationError("");
    setConfirmationSuccess("");

    setApprovalError("");
    setApprovalSuccess("");
    setApprovalRemarks("");
  }

  return (
    <div className="mx-auto max-w-7xl space-y-8">
      {/* Dashboard Header */}
      <header>
        <h1 className="text-3xl font-bold text-text-primary">
          Dispatcher Overview
        </h1>

        <p className="mt-2 text-text-secondary">
          Monitor reported emergencies and registered hospitals.
        </p>

        <div className="mt-3 flex items-center gap-2 text-sm">
          <span
            className={`h-2.5 w-2.5 rounded-full ${
              connectionStatus === "CONNECTED"
                ? "bg-green-500"
                : "bg-amber-500"
            }`}
          />
          <span className="text-text-secondary">
            Live updates: {connectionStatus.toLowerCase()}
          </span>
        </div>
      </header>

      {liveEvent && (
        <div
          role="status"
          className="rounded-lg border border-blue-200 bg-blue-50 p-4 text-sm text-blue-900"
        >
          <strong>
            {liveEvent.event === "HOSPITAL_CASE_ACCEPTED"
              ? "Hospital accepted a case"
              : "Hospital diverted a case"}
          </strong>
          <p className="mt-1">
            {liveEvent.hospital_name} · Incident #{liveEvent.incident_id}
          </p>
          <p className="mt-1 text-xs text-blue-800">
            Received: {formatDate(liveEvent.receivedAt)}
          </p>
        </div>
      )}

      {/* Incident Feed */}
      <section className="rounded-xl border border-border bg-white p-5 shadow-sm">
        <div className="mb-5 flex items-center justify-between">
          <div>
            <h2 className="text-xl font-semibold text-text-primary">
              Recent Incidents
            </h2>

            <p className="mt-1 text-sm text-text-secondary">
              Emergency reports received by RoadAid.
            </p>
          </div>

          <span className="rounded-full bg-primary-light px-3 py-1 text-sm font-medium text-primary">
            {incidents.length} reports
          </span>
        </div>

        {incidentLoading && (
          <p className="text-sm text-text-secondary">
            Loading incidents...
          </p>
        )}

        {incidentError && (
          <p className="rounded-lg bg-red-50 p-4 text-sm text-red-700">
            {incidentError}
          </p>
        )}

        {!incidentLoading && !incidentError && incidents.length === 0 && (
          <p className="rounded-lg bg-slate-50 p-5 text-sm text-slate-500">
            No incidents have been reported yet.
          </p>
        )}

        {!incidentLoading && !incidentError && incidents.length > 0 && (
          <div className="space-y-3">
            {incidents.map((incident) => {
              const isSelected = selectedIncidentId === incident.id;

              return (
                <article
                  key={incident.id}
                  className={`rounded-lg border p-4 transition-colors ${
                    isSelected
                      ? "border-primary bg-blue-50/40"
                      : "border-border"
                  }`}
                >
                  <div className="flex flex-wrap items-start justify-between gap-3">
                    <div>
                      <h3 className="font-semibold text-text-primary">
                        {incident.incident_code}
                      </h3>

                      <p className="mt-1 text-xs text-text-secondary">
                        Reported: {formatDate(incident.created_at)}
                      </p>
                    </div>

                    <span className="rounded-full bg-amber-50 px-3 py-1 text-xs font-medium capitalize text-amber-700">
                      {incident.status}
                    </span>
                  </div>

                  <div className="mt-4 grid gap-3 text-sm sm:grid-cols-2 lg:grid-cols-4">
                    <div>
                      <p className="text-xs text-text-secondary">
                        Conscious
                      </p>
                      <p className="mt-1 font-medium">
                        {observationLabel(incident.conscious)}
                      </p>
                    </div>

                    <div>
                      <p className="text-xs text-text-secondary">
                        Reporter breathing observation
                      </p>
                      <p className="mt-1 font-medium">
                        {observationLabel(incident.breathing)}
                      </p>
                    </div>

                    <div>
                      <p className="text-xs text-text-secondary">
                        Heavy bleeding
                      </p>
                      <p className="mt-1 font-medium">
                        {observationLabel(incident.heavy_bleeding)}
                      </p>
                    </div>

                    <div>
                      <p className="text-xs text-text-secondary">
                        Suspected head injury
                      </p>
                      <p className="mt-1 font-medium">
                        {observationLabel(incident.suspected_head_injury)}
                      </p>
                    </div>
                  </div>

                  <div className="mt-4 border-t border-border pt-3 text-xs text-text-secondary">
                    Location: {incident.latitude.toFixed(5)},{" "}
                    {incident.longitude.toFixed(5)}
                  </div>

                  {incident.description && (
                    <p className="mt-2 text-sm text-text-secondary">
                      {incident.description}
                    </p>
                  )}

                  <button
                    type="button"
                    onClick={() => handleSelectIncident(incident.id)}
                    aria-pressed={isSelected}
                    className="mt-4 text-sm font-semibold text-primary hover:underline"
                  >
                    {isSelected
                      ? "Selected incident"
                      : "View incident details →"}
                  </button>
                </article>
              );
            })}
          </div>
        )}
      </section>

      {/* Emergency Operations Map */}
      <DispatcherMap
        hospitals={hospitals}
        incidents={incidents}
        selectedIncidentId={selectedIncidentId}
      />

      {/* Selected Incident Details */}
      {selectedIncident && (
        <section className="rounded-xl border border-primary/30 bg-white p-5 shadow-sm">
          <div className="mb-5">
            <p className="text-xs font-semibold uppercase tracking-wide text-primary">
              Selected Incident
            </p>

            <h2 className="mt-1 text-xl font-bold text-text-primary">
              {selectedIncident.incident_code}
            </h2>

            <p className="mt-1 text-sm text-text-secondary">
              Reported: {formatDate(selectedIncident.created_at)}
            </p>
          </div>

          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            <div>
              <p className="text-xs text-text-secondary">Incident ID</p>
              <p className="mt-1 font-semibold">
                #{selectedIncident.id}
              </p>
            </div>

            <div>
              <p className="text-xs text-text-secondary">Patient count</p>
              <p className="mt-1 font-semibold">
                {selectedIncident.patient_count}
              </p>
            </div>

            <div>
              <p className="text-xs text-text-secondary">Incident status</p>
              <p className="mt-1 font-semibold capitalize">
                {selectedIncident.status}
              </p>
            </div>

            <div className="sm:col-span-2 lg:col-span-3">
              <p className="text-xs text-text-secondary">
                Crash coordinates
              </p>

              <p className="mt-1 font-semibold">
                {selectedIncident.latitude.toFixed(5)},{" "}
                {selectedIncident.longitude.toFixed(5)}
              </p>
            </div>
          </div>

          {/* Reported Observations */}
          <div className="mt-5 border-t border-border pt-4">
            <h3 className="mb-3 font-semibold text-text-primary">
              Reported Observations
            </h3>

            <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
              {[
                ["Conscious", selectedIncident.conscious],
                ["Breathing", selectedIncident.breathing],
                ["Heavy bleeding", selectedIncident.heavy_bleeding],
                [
                  "Suspected head injury",
                  selectedIncident.suspected_head_injury,
                ],
              ].map(([label, value]) => (
                <div key={label} className="rounded-lg bg-slate-50 p-3">
                  <p className="text-xs text-text-secondary">{label}</p>
                  <p className="mt-1 font-semibold">
                    {observationLabel(value)}
                  </p>
                </div>
              ))}
            </div>
          </div>

          {/* Dispatcher Breathing Confirmation */}
          <div className="mt-5 rounded-xl border border-blue-200 bg-blue-50/50 p-4">
            <div>
              <h3 className="font-semibold text-text-primary">
                Dispatcher Breathing Confirmation
              </h3>

              <p className="mt-1 text-sm text-text-secondary">
                Record a dispatcher-confirmed observation separately from
                the original reporter response.
              </p>
            </div>

            <div className="mt-4 grid gap-3 sm:grid-cols-2">
              <div>
                <p className="text-xs text-text-secondary">
                  Original reporter observation
                </p>
                <p className="mt-1 font-semibold">
                  {observationLabel(selectedIncident.breathing)}
                </p>
              </div>

              <div>
                <p className="text-xs text-text-secondary">
                  Dispatcher-confirmed observation
                </p>
                <p className="mt-1 font-semibold">
                  {observationLabel(selectedIncident.breathing_confirmed)}
                </p>
              </div>
            </div>

            {selectedIncident.breathing_confirmed_at && (
              <p className="mt-3 text-xs text-text-secondary">
                Confirmed at:{" "}
                {formatDate(selectedIncident.breathing_confirmed_at)}
              </p>
            )}

            <div className="mt-4">
              <p className="mb-2 text-sm font-medium text-text-primary">
                Confirm breathing observation
              </p>

              <div className="flex flex-wrap gap-3">
                <button
                  type="button"
                  disabled={confirmationLoading}
                  onClick={() => handleBreathingConfirmation(true)}
                  className="rounded-lg bg-green-700 px-4 py-2 text-sm font-semibold text-white transition hover:bg-green-800 disabled:cursor-not-allowed disabled:opacity-50"
                >
                  {confirmationLoading ? "Saving..." : "Confirm Yes"}
                </button>

                <button
                  type="button"
                  disabled={confirmationLoading}
                  onClick={() => handleBreathingConfirmation(false)}
                  className="rounded-lg bg-red-700 px-4 py-2 text-sm font-semibold text-white transition hover:bg-red-800 disabled:cursor-not-allowed disabled:opacity-50"
                >
                  {confirmationLoading ? "Saving..." : "Confirm No"}
                </button>
              </div>
            </div>

            {confirmationError && (
              <p role="alert" className="mt-3 text-sm text-red-700">
                {confirmationError}
              </p>
            )}

            {confirmationSuccess && (
              <p role="status" className="mt-3 text-sm text-green-800">
                {confirmationSuccess}
              </p>
            )}
          </div>

          {selectedIncident.description && (
            <div className="mt-4 border-t border-border pt-4">
              <h3 className="font-semibold text-text-primary">
                Description
              </h3>

              <p className="mt-1 text-sm text-text-secondary">
                {selectedIncident.description}
              </p>
            </div>
          )}
        </section>
      )}

      {/* Routing Recommendation */}
      {selectedIncident && (
        <section
          className="space-y-4"
          aria-label="Selected incident routing"
        >
          <div>
            <h2 className="text-xl font-bold text-text-primary">
              Routing Evaluation
            </h2>

            <p className="mt-1 text-sm text-text-secondary">
              Decision-support evaluation for{" "}
              {selectedIncident.incident_code}.
            </p>
          </div>

          {routingLoading && (
            <div
              role="status"
              className="rounded-xl border border-blue-200 bg-blue-50 p-5 text-sm text-blue-800"
            >
              Evaluating hospital capabilities and calculating a route...
            </div>
          )}

          {routingError && (
            <div
              role="alert"
              className="rounded-xl border border-amber-200 bg-amber-50 p-5 text-sm text-amber-800"
            >
              <p className="font-semibold">Routing evaluation failed</p>
              <p className="mt-1">{routingError}</p>
            </div>
          )}

          {routing && (
            <>
              <RoutingRecommendation evaluation={routing} />

              {/* Dispatcher Approval */}
              <section
                className="rounded-xl border border-border bg-white p-5 shadow-sm"
                aria-label="Dispatcher approval"
              >
                <div className="flex flex-wrap items-start justify-between gap-3">
                  <div>
                    <h3 className="text-lg font-semibold text-text-primary">
                      Dispatcher Review & Approval
                    </h3>

                    <p className="mt-1 text-sm text-text-secondary">
                      Review the routing recommendation before recording
                      a decision.
                    </p>
                  </div>

                  <span
                    className={`rounded-full px-3 py-1 text-xs font-semibold ${
                      approvalStatus === "APPROVED"
                        ? "bg-green-100 text-green-800"
                        : approvalStatus === "REJECTED"
                          ? "bg-red-100 text-red-800"
                          : "bg-amber-100 text-amber-800"
                    }`}
                  >
                    {approvalStatusLabel(approvalStatus)}
                  </span>
                </div>

                {approvalLoading && (
                  <p role="status" className="mt-4 text-sm text-text-secondary">
                    Checking approval status...
                  </p>
                )}

                {approvalStatusError && (
                  <p role="alert" className="mt-4 text-sm text-amber-700">
                    {approvalStatusError}
                  </p>
                )}

                {approvalRecord && (
                  <div className="mt-4 rounded-lg bg-slate-50 p-4">
                    <p className="text-sm font-medium text-text-primary">
                      Decision recorded: {approvalRecord.decision}
                    </p>

                    <p className="mt-1 text-xs text-text-secondary">
                      Recorded at: {formatDate(approvalRecord.created_at)}
                    </p>

                    {approvalRecord.remarks && (
                      <p className="mt-2 text-sm text-text-secondary">
                        Remarks: {approvalRecord.remarks}
                      </p>
                    )}
                  </div>
                )}

                {isEscalation && (
                  <div className="mt-4 rounded-lg border border-amber-200 bg-amber-50 p-4">
                    <p className="font-semibold text-amber-900">
                      Escalation requires further coordination
                    </p>

                    <p className="mt-1 text-sm text-amber-800">
                      This recommendation cannot be approved as a normal
                      hospital route. The dispatcher must coordinate
                      through the appropriate escalation process.
                    </p>
                  </div>
                )}

                {!hasDefinitiveDestination && !isEscalation && (
                  <p className="mt-4 text-sm text-amber-700">
                    No definitive destination is available for approval.
                  </p>
                )}

                {!isEscalation && hasDefinitiveDestination && (
                  <div className="mt-5 space-y-3">
                    <label
                      htmlFor="approval-remarks"
                      className="block text-sm font-medium text-text-primary"
                    >
                      Dispatcher remarks (optional)
                    </label>

                    <textarea
                      id="approval-remarks"
                      value={approvalRemarks}
                      onChange={(event) =>
                        setApprovalRemarks(event.target.value)
                      }
                      maxLength={2000}
                      rows={3}
                      placeholder="Enter review notes or reason for rejection..."
                      disabled={approvalSubmitting}
                      className="w-full rounded-lg border border-border p-3 text-sm outline-none focus:border-primary focus:ring-2 focus:ring-primary/20 disabled:bg-slate-100"
                    />

                    <p className="text-right text-xs text-text-secondary">
                      {approvalRemarks.length}/2000
                    </p>

                    <div className="flex flex-wrap gap-3">
                      <button
                        type="button"
                        disabled={!canSubmitApproval}
                        onClick={() =>
                          handleDispatchDecision("APPROVED")
                        }
                        className="rounded-lg bg-green-700 px-5 py-2.5 text-sm font-semibold text-white transition hover:bg-green-800 disabled:cursor-not-allowed disabled:opacity-50"
                      >
                        {approvalSubmitting
                          ? "Submitting..."
                          : "Approve Recommendation"}
                      </button>

                      <button
                        type="button"
                        disabled={!canSubmitApproval}
                        onClick={() =>
                          handleDispatchDecision("REJECTED")
                        }
                        className="rounded-lg border border-red-300 bg-white px-5 py-2.5 text-sm font-semibold text-red-700 transition hover:bg-red-50 disabled:cursor-not-allowed disabled:opacity-50"
                      >
                        {approvalSubmitting
                          ? "Submitting..."
                          : "Reject Recommendation"}
                      </button>
                    </div>
                  </div>
                )}

                {approvalError && (
                  <p role="alert" className="mt-4 text-sm text-red-700">
                    {approvalError}
                  </p>
                )}

                {approvalSuccess && (
                  <p role="status" className="mt-4 text-sm text-green-800">
                    {approvalSuccess}
                  </p>
                )}

                <div className="mt-5 border-t border-border pt-4">
                  <p className="text-xs text-text-secondary">
                    Prototype limitation: this records a dispatcher
                    decision only. Dispatcher identity is not authenticated,
                    and no ambulance dispatch or hospital communication
                    occurs.
                  </p>
                </div>
              </section>
            </>
          )}
        </section>
      )}

      {/* Hospital Overview */}
      <section className="rounded-xl border border-border bg-white p-5 shadow-sm">
        <div className="mb-5 flex items-center justify-between">
          <div>
            <h2 className="text-xl font-semibold text-text-primary">
              Registered Hospitals
            </h2>

            <p className="mt-1 text-sm text-text-secondary">
              Current prototype hospital capacity information.
            </p>
          </div>

          <span className="rounded-full bg-primary-light px-3 py-1 text-sm font-medium text-primary">
            {hospitals.length} hospitals
          </span>
        </div>

        {hospitalLoading && (
          <p className="text-sm text-text-secondary">
            Loading hospitals...
          </p>
        )}

        {hospitalError && (
          <p className="rounded-lg bg-red-50 p-4 text-sm text-red-700">
            {hospitalError}
          </p>
        )}

        {!hospitalLoading && !hospitalError && hospitals.length === 0 && (
          <p className="text-sm text-text-secondary">
            No hospitals found.
          </p>
        )}

        {!hospitalLoading && !hospitalError && hospitals.length > 0 && (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="border-b border-border text-text-secondary">
                <tr>
                  <th className="px-3 py-3">Hospital</th>
                  <th className="px-3 py-3">Trauma level</th>
                  <th className="px-3 py-3">Available beds</th>
                  <th className="px-3 py-3">ER bays</th>
                  <th className="px-3 py-3">Diversion</th>
                </tr>
              </thead>

              <tbody>
                {hospitals.map((hospital) => (
                  <tr
                    key={hospital.id}
                    className="border-b border-border last:border-0"
                  >
                    <td className="px-3 py-4">
                      <p className="font-medium text-text-primary">
                        {hospital.name}
                      </p>

                      <p className="mt-1 text-xs text-text-secondary">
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
                            : "bg-slate-100 text-slate-700"
                        }`}
                      >
                        {hospital.is_diverted
                          ? "Diverted"
                          : "Not diverted"}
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
  );
}

export default DispatcherPage;
