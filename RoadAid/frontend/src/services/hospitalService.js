
import { apiRequest } from "./api";

export function getHospitals() {
  return apiRequest("/hospitals");
}

export function getHospitalCases(hospitalId) {
  return apiRequest(`/hospitals/${hospitalId}/cases`);
}

export function updateHospitalCaseDecision(
  hospitalId,
  caseId,
  decision
) {
  return apiRequest(
    `/hospitals/${hospitalId}/cases/${caseId}/decision`,
    {
      method: "POST",
      body: JSON.stringify({ decision }),
    }
  );
}
