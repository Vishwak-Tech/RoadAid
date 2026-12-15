
import { apiRequest } from "./api";

export function evaluateRoute(incidentId) {
  return apiRequest("/routing/evaluate", {
    method: "POST",
    body: JSON.stringify({
      incident_id: incidentId,
    }),
  });
}
