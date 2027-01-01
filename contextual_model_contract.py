"""Verified contracts for contextual candidate models.

A contract is the only description of a candidate model that inference may
trust: it pins the ordered input manifest, the season policy, the missing-data
policy and the artifact fingerprint. A contract is never created for a model
that was not trained under a recorded owner decision, and owner approval for
inference is pinned to the contract file's SHA-256.
"""

import hashlib
import json
import re
from pathlib import Path

from contextual_pregame_features import SERVING_SEASON, WINDOWS
from contextual_research_dataset import FEATURE_SPECS, POSITIONS, ROLLING_FEATURES, column_name
from player_model_registry import POSITION_TARGETS

CONTRACT_VERSION = "1.0.0"
MODEL_KIND = "contextual_candidate"
ORIGINAL_ROLLING_GROUP = "original_rolling"
CONTRACT_SUFFIX = ".contract.json"
ROOT = Path(__file__).resolve().parent
CONTRACT_DIRECTORY = ROOT / "research_models" / "contextual_candidates"
HEX64 = re.compile(r"^[0-9a-f]{64}$")

_CATALOG = {name: (group, windowed) for name, group, windowed in FEATURE_SPECS}
_ROLLING = set(ROLLING_FEATURES)
REQUIRED_FIELDS = (
    "contract_version", "contract_id", "model_kind", "position", "target",
    "outcome_type", "model_family", "artifact_file", "artifact_sha256",
    "feature_manifest", "missing_value_policy", "input_season_policy",
    "training", "evaluation", "frozen_reference", "validation_status",
    "strict_point_in_time_eligible", "operational_prediction_authorized",
    "independent_validation_established",
)


class ContractError(ValueError):
    pass


SNAP_FEATURES = {"prior_offensive_snaps_mean", "prior_offensive_snap_share_mean"}


def feature_entry(feature_id, window=None):
    if feature_id in _ROLLING:
        if window is not None:
            raise ContractError(f"Original rolling feature takes no window: {feature_id}")
        return {
            "name": feature_id, "feature_id": feature_id,
            "group": ORIGINAL_ROLLING_GROUP, "window": None, "source": "rolling",
            "semantics": "observed_statistic",
        }
    if feature_id not in _CATALOG:
        raise ContractError(f"Unknown or unavailable contextual feature: {feature_id}")
    group, windowed = _CATALOG[feature_id]
    if windowed != (window is not None) or (window is not None and window not in WINDOWS):
        raise ContractError(f"Invalid window for feature: {feature_id}")
    return {
        "name": column_name(feature_id, windowed, window), "feature_id": feature_id,
        "group": group, "window": window, "source": "contextual",
        "semantics": (
            "observed_prior_workload_not_an_expected_workload_estimate"
            if feature_id in SNAP_FEATURES else "observed_statistic"
        ),
    }


def sha256_file(path):
    with Path(path).open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def _canonical(contract):
    body = {key: value for key, value in contract.items() if key != "contract_id"}
    return json.dumps(body, sort_keys=True, separators=(",", ":"), default=str).encode()


def expected_contract_id(contract):
    digest = hashlib.sha256(_canonical(contract)).hexdigest()[:12]
    return f'ctx-{contract["position"].lower()}-{contract["target"]}-{digest}'


def build_contract(
    *, position, target, outcome_type, model_family, artifact_file, artifact_sha256,
    features, training, evaluation, frozen_reference,
):
    contract = {
        "contract_version": CONTRACT_VERSION,
        "model_kind": MODEL_KIND,
        "position": position,
        "target": target,
        "outcome_type": outcome_type,
        "model_family": model_family,
        "artifact_file": artifact_file,
        "artifact_sha256": artifact_sha256,
        "feature_manifest": [feature_entry(*item) for item in features],
        "missing_value_policy": "reject",
        "input_season_policy": {
            "inference_season": SERVING_SEASON,
            "same_season_windows": True,
            "previous_season_fallbacks": False,
        },
        "training": training,
        "evaluation": evaluation,
        "frozen_reference": frozen_reference,
        "validation_status": "experimental_retrospective_candidate",
        "strict_point_in_time_eligible": False,
        "operational_prediction_authorized": False,
        "independent_validation_established": False,
    }
    contract["contract_id"] = expected_contract_id(contract)
    return contract


def write_contract(contract, directory):
    validate_contract(contract)
    path = Path(directory) / f'{contract["contract_id"]}{CONTRACT_SUFFIX}'
    if path.exists():
        raise ContractError("Contract already exists")
    path.write_text(json.dumps(contract, indent=2, sort_keys=True), encoding="utf-8")
    return path, sha256_file(path)


def validate_contract(contract, artifact_path=None):
    """Raise ContractError unless the contract (and artifact, if given) is sound."""
    if not isinstance(contract, dict):
        raise ContractError("Contract must be an object")
    missing = [field for field in REQUIRED_FIELDS if field not in contract]
    if missing:
        raise ContractError(f"Missing contract fields: {missing}")
    if contract["contract_version"] != CONTRACT_VERSION:
        raise ContractError("Unsupported contract version")
    if contract["model_kind"] != MODEL_KIND:
        raise ContractError("Not a contextual candidate contract")
    position, target = contract["position"], contract["target"]
    if position not in POSITIONS or target not in POSITION_TARGETS.get(position, {}):
        raise ContractError("Unsupported position or target")
    if contract["outcome_type"] != POSITION_TARGETS[position][target]:
        raise ContractError("Outcome type does not match the target registry")
    if contract["contract_id"] != expected_contract_id(contract):
        raise ContractError("Contract identifier does not match its content")
    if contract["missing_value_policy"] != "reject":
        raise ContractError("Only the reject-on-missing policy is supported")
    season_policy = contract["input_season_policy"]
    if season_policy != {
        "inference_season": SERVING_SEASON,
        "same_season_windows": True,
        "previous_season_fallbacks": False,
    }:
        raise ContractError("Input season policy violates the same-season restriction")
    if (
        contract["strict_point_in_time_eligible"] is not False
        or contract["operational_prediction_authorized"] is not False
        or contract["independent_validation_established"] is not False
    ):
        raise ContractError("Contract overstates validation or authorization")
    if contract["validation_status"] != "experimental_retrospective_candidate":
        raise ContractError("Unsupported validation status")
    if not isinstance(contract["artifact_sha256"], str) or not HEX64.match(contract["artifact_sha256"]):
        raise ContractError("Invalid artifact fingerprint")
    artifact_file = contract["artifact_file"]
    if not isinstance(artifact_file, str) or Path(artifact_file).name != artifact_file:
        raise ContractError("Artifact must be a plain file name")
    manifest = contract["feature_manifest"]
    if not isinstance(manifest, list) or not manifest:
        raise ContractError("Feature manifest is empty")
    names = []
    for entry in manifest:
        if not isinstance(entry, dict):
            raise ContractError("Invalid feature entry")
        expected = feature_entry(entry.get("feature_id"), entry.get("window"))
        if entry != expected:
            raise ContractError(f"Feature entry does not match the catalog: {entry.get('name')}")
        names.append(entry["name"])
    if len(set(names)) != len(names):
        raise ContractError("Duplicate features in manifest")
    for section in ("training", "evaluation", "frozen_reference"):
        if not isinstance(contract[section], dict) or not contract[section]:
            raise ContractError(f"Missing {section} record")
    training = contract["training"]
    for field in (
        "authorization_decision_id", "policy_id", "training_dataset_sha256",
        "training_seasons", "training_weeks", "evaluation_periods", "trained_at_utc",
    ):
        if not training.get(field):
            raise ContractError(f"Training record lacks {field}")
    if training["training_seasons"] != [SERVING_SEASON]:
        raise ContractError("Candidate models must be trained on 2026 observations only")
    if not isinstance(contract["evaluation"].get("inference_eligible"), bool):
        raise ContractError("Evaluation must record inference eligibility")
    if not HEX64.match(str(training["training_dataset_sha256"])):
        raise ContractError("Invalid training dataset fingerprint")
    reference = contract["frozen_reference"]
    if not reference.get("dataset_id") or not HEX64.match(str(reference.get("artifact_sha256", ""))):
        raise ContractError("Frozen reference is not pinned")
    if artifact_path is not None:
        artifact_path = Path(artifact_path)
        if artifact_path.name != artifact_file or not artifact_path.is_file():
            raise ContractError("Contract artifact is missing")
        if sha256_file(artifact_path) != contract["artifact_sha256"]:
            raise ContractError("Artifact fingerprint does not match the contract")
        import joblib

        pipeline = joblib.load(artifact_path)
        count = getattr(pipeline, "n_features_in_", None)
        if count is not None and int(count) != len(names):
            raise ContractError("Artifact input width does not match the manifest")
        declared = getattr(pipeline, "feature_names_in_", None)
        if declared is not None and list(declared) != names:
            raise ContractError("Artifact input order does not match the manifest")
    return contract


class ContractRecord:
    def __init__(self, contract, path, file_sha256):
        self.contract = contract
        self.path = Path(path)
        self.file_sha256 = file_sha256
        self.artifact_path = self.path.parent / contract["artifact_file"]


def discover_contracts(base=None):
    base = Path(base or CONTRACT_DIRECTORY)
    paths = sorted(
        base.glob(f"*/*{CONTRACT_SUFFIX}"),
        key=lambda path: (path.parent.name, path.name), reverse=True,
    )
    records, problems = [], []
    for path in paths:
        try:
            contract = json.loads(path.read_text(encoding="utf-8"))
            validate_contract(contract)
            records.append(ContractRecord(contract, path, sha256_file(path)))
        except (OSError, ValueError) as exc:
            problems.append((str(path), str(exc)))
    return records, problems


def select_contract(position, target, approved_sha256, base=None):
    """Newest verified contract for the target whose file hash the owner approved."""
    approved = {str(item) for item in (approved_sha256 or ())}
    records, problems = discover_contracts(base)
    candidates = [
        record for record in records
        if record.contract["position"] == position and record.contract["target"] == target
    ]
    if not candidates:
        raise ContractError(f"No contextual candidate contract exists for {position}/{target}")
    for record in candidates:
        if record.file_sha256 not in approved:
            continue
        validate_contract(record.contract, record.artifact_path)
        return record
    raise ContractError(
        f"No contextual contract for {position}/{target} is pinned by an owner decision"
    )
