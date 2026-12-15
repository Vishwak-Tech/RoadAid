
import { apiRequest } from "./api";

export function createIncident(incidentData) {
  return apiRequest("/incidents", {
    method: "POST",
    body: JSON.stringify(incidentData),
  });
}
