
import { apiRequest } from "./api";

export function createIncident(incidentData) {
  return apiRequest("/incidents", {
    method: "POST",
    body: JSON.stringify(incidentData),
  });
}

export function getIncidents() {
  return apiRequest("/incidents");
}

export function confirmIncidentBreathing(incidentId, breathing) {
  return apiRequest(`/incidents/${incidentId}/confirm-breathing`, {
    method: "POST",
    body: JSON.stringify({ breathing }),
  });
}
