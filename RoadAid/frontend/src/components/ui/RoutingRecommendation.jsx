
const decisionLabels = {
  ROUTE_DIRECT_DEFINITIVE: "Direct definitive care",
  ROUTE_STABILIZE_FIRST: "Stabilization before definitive care",
  ROUTE_DIRECT_BYPASS_FALLBACK: "Direct care — stabilization bypass",
  ESCALATE_CALL_TO_VERIFY_STALE: "Escalation — verify hospital data",
  ESCALATE_REGIONAL_REROUTE: "Regional rerouting required",
};

const rejectionLabels = {
  REJECT_DIVERTED: "Hospital is currently diverted",
  REJECT_NO_BEDS: "No available beds",
  REJECT_MISSING_CAPABILITY: "Required clinical capability unavailable",
  REJECT_STALE_DATA: "Hospital capability data is too old",
  STAB_REJECT_DIVERTED: "Hospital is diverted",
  STAB_REJECT_NO_BAYS: "No available emergency bays",
  STAB_REJECT_NO_RESUS: "Basic resuscitation capability unavailable",
  STAB_REJECT_STALE: "Stabilization capability data is too old",
};

const flagLabels = {
  FLAG_UNCONFIRMED_BREATHING:
    "Breathing was not confirmed. A conservative routing default was applied.",
  WARN_NO_CLOSER_STABILIZER:
    "No eligible stabilization facility was strictly closer than definitive care.",
  SINGLE_CAPABLE_FACILITY_RISK:
    "Only one capable definitive facility was available. Diversion risk is increased.",
};

const provenanceLabels = {
  TRIGGER_CONFIRMED_OBSERVATION:
    "Routing trigger based on confirmed patient observations.",
  TRIGGER_UNCONFIRMED_BREATHING_DEFAULT:
    "Routing trigger used a conservative default because breathing was unconfirmed.",
};

function formatMinutes(value) {
  if (
    value == null ||
    !Number.isFinite(Number(value)) ||
    Number(value) < 0
  ) {
    return "Not available";
  }

  const minutes = Number(value);

  if (minutes < 60) {
    return `${minutes.toFixed(1)} min`;
  }

  const hours = Math.floor(minutes / 60);
  const remainingMinutes = Math.round(minutes % 60);

  return remainingMinutes === 0
    ? `${hours}h`
    : `${hours}h ${remainingMinutes}m`;
}

function formatConfidence(value) {
  if (
    value == null ||
    !Number.isFinite(Number(value))
  ) {
    return "Not available";
  }

  return `${(Number(value) * 100).toFixed(1)}%`;
}

function formatLabel(value) {
  if (!value) return "Not available";

  return String(value)
    .replaceAll("_", " ")
    .toLowerCase()
    .replace(/\b\w/g, (character) => character.toUpperCase());
}

function StatusValue({ value }) {
  if (value == null) {
    return <span className="text-slate-500">Not available</span>;
  }

  return (
    <span className={value ? "text-amber-700" : "text-green-700"}>
      {value ? "Yes" : "No"}
    </span>
  );
}

function Metric({ label, value }) {
  return (
    <div className="rounded-lg bg-slate-50 p-3">
      <p className="text-xs text-slate-500">{label}</p>
      <p className="mt-1 font-semibold text-[#172554]">{value}</p>
    </div>
  );
}

function RouteLeg({
  number,
  label,
  hospitalName,
  hospitalId,
  eta,
  variant = "blue",
}) {
  const styles =
    variant === "green"
      ? "border-green-200 bg-green-50 text-green-900"
      : "border-blue-200 bg-blue-50 text-blue-900";

  const labelStyles =
    variant === "green" ? "text-green-700" : "text-blue-700";

  return (
    <div className={`rounded-xl border p-4 ${styles}`}>
      <p className={`text-xs font-bold uppercase ${labelStyles}`}>
        Leg {number} · {label}
      </p>

      <h3 className="mt-2 text-lg font-bold">
        {hospitalName}
      </h3>

      <p className="mt-1 text-sm opacity-80">
        Hospital ID: {hospitalId ?? "Not available"}
      </p>

      <p className="mt-3 font-semibold">
        Estimated travel time: {formatMinutes(eta)}
      </p>
    </div>
  );
}

function RoutingRecommendation({ evaluation }) {
  if (!evaluation || typeof evaluation !== "object") return null;

  const trigger = evaluation.trigger ?? {};
  const route = evaluation.route ?? {};
  const ranking = Array.isArray(evaluation.ranking)
    ? evaluation.ranking
    : [];
  const rejections = Array.isArray(evaluation.rejections)
    ? evaluation.rejections
    : [];
  const directBypassAlternative =
    evaluation.direct_bypass_alternative ?? null;
  const etaMetadata = evaluation.eta_metadata ?? null;

  const decision =
    route.decision || trigger.decision || "UNKNOWN";

  const isStabilizeFirst =
    decision === "ROUTE_STABILIZE_FIRST";

  //const isEscalation = decision.startsWith("ESCALATE_");

  const stabilizationHospitalId =
    route.leg_1?.destination_hospital_id ??
    trigger.stabilization_hospital_id;

  const definitiveHospitalId = isStabilizeFirst
    ? route.leg_2?.destination_hospital_id
    : route.destination_hospital_id;

  // A two-leg route contains its definitive ranking inside leg_2.
  const displayedRanking = isStabilizeFirst
    ? (Array.isArray(route.leg_2?.ranking) ? route.leg_2.ranking : [])
    : ranking;

  // Collect hospital information from all returned API sections.
  const allHospitalRecords = [
    ...ranking,
    ...displayedRanking,
    ...rejections,
    ...(Array.isArray(directBypassAlternative?.ranking) ? directBypassAlternative.ranking : []),
  ];

  function getHospitalName(hospitalId) {
    if (hospitalId == null) return "Not available";

    return (
      allHospitalRecords.find(
        (hospital) => hospital.hospital_id === hospitalId,
      )?.hospital_name || `Hospital ${hospitalId}`
    );
  }

  const selectedHospital = displayedRanking.find(
    (hospital) => hospital.hospital_id === definitiveHospitalId,
  );

  const stabilizationHospitalName = getHospitalName(
    stabilizationHospitalId,
  );

  const definitiveHospitalName = getHospitalName(
    definitiveHospitalId,
  );

  const combinedEta =
    isStabilizeFirst &&
    route.leg_1?.eta_min != null &&
    route.leg_2?.eta_min != null
      ? Number(route.leg_1.eta_min) +
        Number(route.leg_2.eta_min)
      : null;

  const directBypassHospitalId =
    directBypassAlternative?.destination_hospital_id;

  const directBypassHospitalName = getHospitalName(
    directBypassHospitalId,
  );

  const flags = Array.isArray(trigger.flags) ? trigger.flags : [];

  return (
    <section className="space-y-6" aria-label="Routing recommendation">

      {/* 1. Main recommendation */}
      <div className="rounded-xl border border-blue-200 bg-white p-5 shadow-sm">
        <p className="text-sm font-medium text-blue-700">
          RoadAid routing recommendation
        </p>

        <h2 className="mt-2 text-xl font-bold text-[#172554]">
          {decisionLabels[decision] || formatLabel(decision)}
        </h2>

        {isStabilizeFirst ? (
          <>
            <p className="mt-3 text-sm leading-6 text-slate-600">
              A valid stabilization facility is strictly closer
              than definitive care. The route therefore contains
              two legs.
            </p>

            <div className="mt-5 space-y-3">
              <RouteLeg
                number={1}
                label="Initial stabilization"
                hospitalName={stabilizationHospitalName}
                hospitalId={stabilizationHospitalId}
                eta={route.leg_1?.eta_min}
                variant="blue"
              />

              <div className="flex justify-center">
                <span className="rounded-full bg-slate-100 px-3 py-2 text-xs font-medium text-slate-600">
                  Continue after stabilization
                </span>
              </div>

              <RouteLeg
                number={2}
                label="Definitive care"
                hospitalName={definitiveHospitalName}
                hospitalId={definitiveHospitalId}
                eta={route.leg_2?.eta_min}
                variant="green"
              />
            </div>

            <div className="mt-4 rounded-lg bg-slate-50 p-4">
              <p className="text-sm text-slate-600">
                Combined estimated travel time
              </p>

              <p className="mt-1 text-xl font-bold text-[#172554]">
                {formatMinutes(combinedEta)}
              </p>

              <p className="mt-1 text-xs text-slate-500">
                Travel time for both legs only. Stabilization
                dwell time is not included.
              </p>
            </div>
          </>
        ) : selectedHospital ? (
          <div className="mt-4 rounded-lg bg-blue-50 p-4">
            <p className="text-sm text-slate-600">
              Recommended definitive destination
            </p>

            <h3 className="mt-1 text-lg font-bold text-blue-900">
              {selectedHospital.hospital_name}
            </h3>

            <p className="mt-1 text-sm text-slate-600">
              Hospital ID: {selectedHospital.hospital_id}
            </p>

            <p className="mt-2 font-semibold text-blue-800">
              Estimated travel time: {formatMinutes(route.eta_min)}
            </p>
          </div>
        ) : (
          <div className="mt-4 rounded-lg border border-amber-200 bg-amber-50 p-4">
            <p className="font-semibold text-amber-900">
              No definitive destination was selected.
            </p>

            <p className="mt-1 text-sm text-amber-800">
              Dispatcher review and further coordination are required.
            </p>
          </div>
        )}

        <div className="mt-5">
          <h3 className="font-semibold text-slate-800">
            Why this decision?
          </h3>

          <p className="mt-1 text-sm leading-6 text-slate-600">
            {trigger.reason ||
              "No explanation was returned by the routing engine."}
          </p>
        </div>

        {trigger.trigger_provenance && (
          <div className="mt-4 rounded-lg bg-slate-50 p-3">
            <p className="text-xs font-semibold text-slate-500">
              Trigger provenance
            </p>

            <p className="mt-1 text-sm text-slate-700">
              {provenanceLabels[trigger.trigger_provenance] ||
                formatLabel(trigger.trigger_provenance)}
            </p>
          </div>
        )}

        {flags.length > 0 && (
          <div className="mt-4 rounded-lg border border-amber-200 bg-amber-50 p-4">
            <h3 className="font-semibold text-amber-900">
              Routing warnings
            </h3>

            <ul className="mt-2 list-disc space-y-2 pl-5 text-sm text-amber-800">
              {flags.map((flag) => (
                <li key={flag}>
                  {flagLabels[flag] || formatLabel(flag)}
                </li>
              ))}
            </ul>
          </div>
        )}
      </div>

      {/* 2. Stabilization assessment */}
      <div className="rounded-xl border border-[#E2EAF5] bg-white p-5">
        <h3 className="font-semibold text-[#172554]">
          Stabilization assessment
        </h3>

        <div className="mt-4 grid gap-3 sm:grid-cols-2">
          <Metric
            label="Observation requires stabilization"
            value={
              <StatusValue
                value={trigger.observation_requires_stabilization}
              />
            }
          />

          <Metric
            label="Stabilization required by routing rule"
            value={
              <StatusValue value={trigger.need_stabilization} />
            }
          />

          <Metric
            label="Definitive hospital ETA from incident"
            value={formatMinutes(trigger.eta_capable_min)}
          />

          <Metric
            label="Stabilization hospital ETA from incident"
            value={formatMinutes(trigger.eta_stabilizer_min)}
          />
        </div>

        <p className="mt-3 text-xs leading-5 text-slate-500">
          An observation requiring stabilization does not
          automatically mean an intermediate stop is required.
          The routing rule also evaluates the definitive-care ETA
          and stabilization-facility availability.
        </p>
      </div>

      {/* 3. Direct bypass alternative */}
      {isStabilizeFirst && directBypassAlternative && (
        <div className="rounded-xl border border-[#E2EAF5] bg-white p-5">
          <h3 className="font-semibold text-[#172554]">
            Direct-bypass alternative
          </h3>

          <p className="mt-2 text-sm text-slate-600">
            The engine also evaluated a direct route to definitive care.
            This is shown for comparison, not as the selected route.
          </p>

          <div className="mt-3 rounded-lg bg-slate-50 p-4">
            <p className="font-semibold text-slate-800">
              {directBypassHospitalName}
            </p>

            <p className="mt-1 text-sm text-slate-600">
              Hospital ID: {directBypassHospitalId ?? "Not available"}
            </p>

            <p className="mt-2 font-semibold text-slate-800">
              {formatMinutes(directBypassAlternative.eta_min)}
            </p>
          </div>
        </div>
      )}

      {/* 4. Hospital ranking */}
      <div className="rounded-xl border border-[#E2EAF5] bg-white p-5">
        <h3 className="font-semibold text-[#172554]">
          {isStabilizeFirst
            ? "Definitive hospital ranking from stabilization facility"
            : "Eligible definitive hospital ranking"}
        </h3>

        {displayedRanking.length === 0 ? (
          <p className="mt-3 text-sm text-slate-500">
            No eligible definitive hospitals were returned.
          </p>
        ) : (
          <div className="mt-4 overflow-x-auto">
            <table className="w-full min-w-[600px] text-left text-sm">
              <thead className="border-b bg-slate-50 text-slate-600">
                <tr>
                  <th className="p-3">Rank</th>
                  <th className="p-3">Hospital</th>
                  <th className="p-3">Base ETA</th>
                  <th className="p-3">Confidence</th>
                  <th className="p-3">Expected time</th>
                </tr>
              </thead>

              <tbody>
                {displayedRanking.map((hospital) => (
                  <tr
                    key={hospital.hospital_id}
                    className="border-b last:border-0"
                  >
                    <td className="p-3 font-semibold">
                      #{hospital.rank}
                    </td>

                    <td className="p-3 font-medium">
                      {hospital.hospital_name}

                      {hospital.hospital_id === definitiveHospitalId && (
                        <span className="ml-2 text-xs font-semibold text-blue-700">
                          Selected
                        </span>
                      )}
                    </td>

                    <td className="p-3">
                      {formatMinutes(hospital.base_eta_min)}
                    </td>

                    <td className="p-3">
                      {formatConfidence(hospital.effective_confidence)}
                    </td>

                    <td className="p-3">
                      {formatMinutes(hospital.expected_time_min)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        <p className="mt-3 text-xs leading-5 text-slate-500">
          Confidence is an approximate data-freshness risk estimate,
          not a calibrated probability of hospital availability.
          Expected time includes the engine's redirect-risk penalty.
        </p>
      </div>

      {/* 5. Hospital rejection explanations */}
      <details className="group rounded-xl border border-[#E2EAF5] bg-white">
        <summary className="flex cursor-pointer list-none items-center justify-between gap-4 p-5">
          <div>
            <h3 className="font-semibold text-[#172554]">
              Why other hospitals were excluded
            </h3>
            <p className="mt-1 text-sm text-slate-500">
              Expand to review the reasons and missing capabilities.
            </p>
          </div>
          <span
            aria-hidden="true"
            className="shrink-0 text-lg text-slate-500 transition-transform group-open:rotate-180"
          >
            ⌄
          </span>
        </summary>

        <div className="border-t border-[#E2EAF5] p-5">
          {rejections.length === 0 ? (
            <p className="text-sm text-slate-500">
              No hospital rejections were returned.
            </p>
          ) : (
            <div className="space-y-3">
              {rejections.map((item, index) => (
                <div
                  key={`${item.hospital_id}-${item.candidate_type}-${index}`}
                  className="rounded-lg border border-slate-100 p-3"
                >
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <p className="font-medium text-slate-800">
                      {item.hospital_name}
                    </p>

                    <span className="rounded-full bg-slate-100 px-2 py-1 text-xs text-slate-600">
                      {formatLabel(item.candidate_type)}
                    </span>
                  </div>

                  <ul className="mt-2 list-disc space-y-1 pl-5 text-sm text-red-700">
                    {(item.reasons || []).map((reason) => (
                      <li key={reason}>
                        {rejectionLabels[reason] || formatLabel(reason)}
                      </li>
                    ))}
                  </ul>

                  {item.missing_capabilities?.length > 0 && (
                    <p className="mt-2 text-xs text-slate-500">
                      Missing capabilities:{" "}
                      {item.missing_capabilities.join(", ")}
                    </p>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      </details>

      {/* 6. ETA and safety limitations */}
      <div className="rounded-xl border border-amber-200 bg-amber-50 p-4">
        <h3 className="font-semibold text-amber-900">
          ETA and operational limitations
        </h3>

        <p className="mt-2 text-sm leading-6 text-amber-800">
          {etaMetadata?.description ||
            "ETA information is approximate and has not been verified against road navigation."}
        </p>

        <p className="mt-2 text-xs text-amber-800">
          ETA method: {etaMetadata?.method || "Not specified"}
        </p>

        <div className="mt-4 border-t border-amber-200 pt-3">
          <p className="text-sm font-semibold text-amber-900">
            Human dispatcher approval required
          </p>

          <p className="mt-1 text-sm leading-6 text-amber-800">
            This prototype provides decision support only.
            It does not contact hospitals or dispatch emergency services.
            Every dispatch requires human review and approval.
          </p>
        </div>
      </div>
    </section>
  );
}

export default RoutingRecommendation;
