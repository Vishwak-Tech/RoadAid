import { apiRequest } from "./api";

export function getHospitals() {
  return apiRequest("/hospitals");
}