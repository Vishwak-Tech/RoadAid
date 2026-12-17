
import { useEffect } from "react";
import {
  CircleMarker,
  MapContainer,
  Popup,
  TileLayer,
  useMap,
} from "react-leaflet";
import "leaflet/dist/leaflet.css";

const CORRIDOR_BOUNDS = {
  minLatitude: 15,
  maxLatitude: 18,
  minLongitude: 77,
  maxLongitude: 80,
};

const DEFAULT_CENTER = [16.7, 78.5];

function isInsideCorridor(latitude, longitude) {
  return (
    Number.isFinite(latitude) &&
    Number.isFinite(longitude) &&
    latitude >= CORRIDOR_BOUNDS.minLatitude &&
    latitude <= CORRIDOR_BOUNDS.maxLatitude &&
    longitude >= CORRIDOR_BOUNDS.minLongitude &&
    longitude <= CORRIDOR_BOUNDS.maxLongitude
  );
}

function MapFocus({ incident }) {
  const map = useMap();

  useEffect(() => {
    if (!incident) return;

    if (
      !isInsideCorridor(incident.latitude, incident.longitude)
    ) {
      return;
    }

    map.flyTo(
      [incident.latitude, incident.longitude],
      11,
      { duration: 0.8 }
    );
  }, [incident, map]);

  return null;
}

function DispatcherMap({
  hospitals = [],
  incidents = [],
  selectedIncidentId = null,
}) {
  const validHospitals = hospitals.filter((hospital) =>
    isInsideCorridor(hospital.latitude, hospital.longitude)
  );

  const validIncidents = incidents.filter((incident) =>
    isInsideCorridor(incident.latitude, incident.longitude)
  );

  const excludedHospitalCount =
    hospitals.length - validHospitals.length;

  const excludedIncidentCount =
    incidents.length - validIncidents.length;

  const selectedIncident = validIncidents.find(
    (incident) => incident.id === selectedIncidentId
  );

  return (
    <section className="overflow-hidden rounded-xl border border-border bg-white shadow-sm">
      <div className="flex flex-wrap items-center justify-between gap-3 p-5">
        <div>
          <h2 className="text-xl font-semibold text-text-primary">
            Emergency Operations Map
          </h2>

          <p className="mt-1 text-sm text-text-secondary">
            Incident and hospital locations around the RoadAid corridor.
          </p>
        </div>

        <div className="flex flex-wrap gap-3 text-xs font-medium">
          <span className="flex items-center gap-2 text-text-primary">
            <span className="h-3 w-3 rounded-full bg-red-500" />
            Incidents
          </span>

          <span className="flex items-center gap-2 text-text-primary">
            <span className="h-3 w-3 rounded-full bg-blue-500" />
            Hospitals
          </span>

          <span className="flex items-center gap-2 text-text-primary">
            <span className="h-3 w-3 rounded-full border-2 border-amber-500 bg-amber-100" />
            Selected incident
          </span>
        </div>
      </div>

      <div className="h-[520px] w-full">
        <MapContainer
          center={DEFAULT_CENTER}
          zoom={8}
          scrollWheelZoom
          className="h-full w-full"
        >
          <TileLayer
            attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          />

          <MapFocus incident={selectedIncident} />

          {validHospitals.map((hospital) => (
            <CircleMarker
              key={`hospital-${hospital.id}`}
              center={[hospital.latitude, hospital.longitude]}
              radius={9}
              pathOptions={{
                color: "#1d4ed8",
                fillColor: "#3b82f6",
                fillOpacity: 0.9,
                weight: 2,
              }}
            >
              <Popup>
                <div className="min-w-48 space-y-1">
                  <strong>{hospital.name}</strong>

                  <p>{hospital.hospital_code}</p>

                  <p>Trauma level: {hospital.trauma_level}</p>

                  <p>
                    Available beds: {hospital.available_trauma_beds}
                  </p>

                  <p>
                    ER bays: {hospital.available_er_bays}
                  </p>

                  <p>
                    Status: {hospital.is_diverted
                      ? "Diverted"
                      : "Not diverted"}
                  </p>

                  <p className="text-xs text-slate-500">
                    Demo facility. Operational status is simulated.
                  </p>
                </div>
              </Popup>
            </CircleMarker>
          ))}

          {validIncidents.map((incident) => {
            const isSelected = incident.id === selectedIncidentId;

            return (
              <CircleMarker
                key={`incident-${incident.id}`}
                center={[incident.latitude, incident.longitude]}
                radius={isSelected ? 12 : 7}
                pathOptions={{
                  color: isSelected ? "#d97706" : "#b91c1c",
                  fillColor: isSelected ? "#f59e0b" : "#ef4444",
                  fillOpacity: 0.9,
                  weight: isSelected ? 4 : 2,
                }}
              >
                <Popup>
                  <div className="min-w-40 space-y-1">
                    <strong>{incident.incident_code}</strong>

                    <p>Status: {incident.status}</p>

                    <p>
                      Reported:{" "}
                      {new Date(incident.created_at).toLocaleString("en-IN")}
                    </p>

                    <p>
                      Breathing:{" "}
                      {incident.breathing === null
                        ? "Unknown"
                        : incident.breathing
                          ? "Yes"
                          : "No"}
                    </p>

                    {isSelected && (
                      <p className="font-semibold text-amber-700">
                        Currently selected
                      </p>
                    )}
                  </div>
                </Popup>
              </CircleMarker>
            );
          })}
        </MapContainer>
      </div>

      {(excludedIncidentCount > 0 || excludedHospitalCount > 0) && (
        <div className="border-t border-amber-200 bg-amber-50 p-4 text-sm text-amber-800">
          <p className="font-semibold">
            Some locations were excluded from the map.
          </p>

          <p className="mt-1">
            Incidents excluded: {excludedIncidentCount} | Hospitals
            excluded: {excludedHospitalCount}
          </p>

          <p className="mt-1 text-xs">
            Locations outside the configured prototype corridor area are
            not displayed. Their database records remain unchanged.
          </p>
        </div>
      )}

      <div className="border-t border-border px-5 py-3 text-xs text-text-secondary">
        Demo hospital data and simulated operational telemetry.
        Map tiles provided by OpenStreetMap.
      </div>
    </section>
  );
}

export default DispatcherMap;
