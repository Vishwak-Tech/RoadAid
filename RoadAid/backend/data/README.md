
# RoadAid Hospital Dataset

## Data provenance

- Hospital names and addresses: Telangana Clinical Establishments Registry.
- Geographic coordinates: to be verified against map sources.
- Trauma capability: prototype classification only.
- Bed availability: simulated operational telemetry.
- ER bay availability: simulated operational telemetry.
- Diversion status: simulated operational telemetry.

## Safety disclosure

Prototype trauma-capability categories are assigned from
published infrastructure criteria, pending official verification.

Simulated operational telemetry does not represent live hospital
capacity or availability.

RoadAid is a hackathon prototype and must not be used for real
emergency dispatch.

## Inclusion rules

1. Include hospitals with a verifiable physical location.
2. Exclude records explicitly marked closed.
3. Exclude diagnostic centres and standalone clinics from
   hospital destination candidates.
4. Preserve the original registry name and address.
5. Never infer clinical capabilities from a hospital's name.
6. Record the source and verification date for every hospital.
