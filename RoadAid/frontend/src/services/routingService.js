
import { apiRequest } from "./api";

export function evaluateRoute(incidentId) {
  return apiRequest("/routing/evaluate", {
    method: "POST",
    body: JSON.stringify({
      incident_id: incidentId,
    }),
  });
}

export function submitDispatchApproval({
  incidentId,
  evaluationFingerprint,
  decision,
  remarks,
}) {
  return apiRequest("/routing/approval", {
    method: "POST",
    body: JSON.stringify({
      incident_id: incidentId,
      evaluation_fingerprint: evaluationFingerprint,
      decision,
      remarks: remarks || null,
    }),
  });
}

export function getDispatchApprovalStatus(incidentId) {
  return apiRequest(`/routing/${incidentId}/approval`);
}
