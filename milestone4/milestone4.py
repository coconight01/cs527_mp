from __future__ import annotations
import json
from pathlib import Path
from typing import List, Dict

from extractSeq import extract_node_sequence
from buildPhases import build_phase_sequence

from itertools import combinations

BASE_DIR = Path(__file__).resolve().parent
GRAPH_ROOT = BASE_DIR.parent / "milestone3" / "graphs"


def find_graph_file(model_name: str, instance_id: str) -> Path:
    candidate = GRAPH_ROOT / f"{model_name}-{instance_id}.json"
    if candidate.exists():
        return candidate

    raise FileNotFoundError(f"Graph not found: {model_name}/{instance_id}")

def extract_phase_sequences(model_name: str, instance_id: str) -> list:
    graph_file = find_graph_file(model_name, instance_id)

    with open(graph_file, "r", encoding="utf-8") as f:
        graph_json = json.load(f)

    step_nodes = extract_node_sequence(graph_json)
    phase_seq = build_phase_sequence(step_nodes)

    return phase_seq

def build_phase_sequence_json(all_trajectories: List[tuple]) -> Dict[str, Dict[str, List[str]]]:
    result: Dict[str, Dict[str, List[str]]] = {}

    for model_name, instance_id in all_trajectories:
        if model_name not in result:
            result[model_name] = {}

        seq = extract_phase_sequences(model_name, instance_id)
        result[model_name][instance_id] = seq

    return result


def shortcuts_backtracks_detection(model_name: str, instance_id: str) -> dict:
    json_path = BASE_DIR / "phase_sequence.json"
    with open(json_path, "r", encoding="utf-8") as f:
        phase_data = json.load(f)
    seq = phase_data[model_name][instance_id]
    if not len(seq):
        return {
            "shortcuts": 0,
            "backtracks": 0,
        }

    shortcuts = 0
    backtracks = 0

    for i in range(len(seq) - 1):
        curr, next = seq[i], seq[i + 1]
        if curr == "L" and next == "V":
            shortcuts += 1
        elif curr == "P" and next == "L" or curr == "V" and next == "P":
            backtracks += 1

    return {
        "shortcuts": shortcuts,
        "backtracks": backtracks,
    }


def check_plan_compliance(model_name: str, instance_id: str) -> dict:
    json_path = BASE_DIR / "phase_sequence.json"
    with open(json_path, "r", encoding="utf-8") as f:
        phase_data = json.load(f)

    seq = phase_data[model_name][instance_id]

    has_localization = "L" in seq
    has_patch = "P" in seq
    has_validation = "V" in seq

    if has_localization:
        first_l_index = seq.index("L")
        patch_before_localization_violation = "P" in seq[:first_l_index]
    else:
        patch_before_localization_violation = "P" in seq

    submit_without_validation_violation = len(seq) > 0 and seq[-1] == "P"

    return {
        "HasLocalization": has_localization,
        "HasPatch": has_patch,
        "HasValidation": has_validation,
        "PatchBeforeLocalizationViolation": patch_before_localization_violation,
        "SubmitWithoutValidationViolation": submit_without_validation_violation,
    }

# def mine_shared_strategy(model_name: str) -> list:
#     pass

def is_subsequence(sub: list, seq: list) -> bool:
    """Helper function to check if 'sub' is a subsequence of 'seq'."""
    it = iter(seq)
    return all(any(c == item for item in it) for c in sub)

def mine_shared_strategy(model_name: str) -> list:
    """
    Computes the longest common phase subsequence across all trajectories
    for a given model to identify shared problem-solving strategies.
    """
    json_path = BASE_DIR / "phase_sequence.json"
    
    # Ensure Task 1 output exists before processing
    if not json_path.exists():
        return []
        
    with open(json_path, "r", encoding="utf-8") as f:
        phase_data = json.load(f)

    if model_name not in phase_data:
        return []

    trajectories = list(phase_data[model_name].values())
    if not trajectories:
        return []

    # Optimization: The common subsequence cannot be longer than the shortest trajectory.
    shortest_seq = min(trajectories, key=len)

    # Generate all unique subsequences from the shortest sequence
    subsequences = set()
    for r in range(len(shortest_seq), 0, -1):
        for combo in combinations(shortest_seq, r):
            subsequences.add(combo)

    # Sort candidates by length in descending order
    sorted_candidates = sorted(list(subsequences), key=len, reverse=True)

    # Return the first candidate that is a subsequence in ALL trajectories
    for candidate in sorted_candidates:
        if all(is_subsequence(list(candidate), seq) for seq in trajectories):
            return list(candidate)

    return []


ALL_TRAJECTORIES = [
    ("deepseek-v3", "django__django-12209"),
    ("deepseek-v3", "django__django-14631"),
    ("deepseek-v3", "django__django-14771"),
    ("deepseek-v3", "django__django-15741"),
    ("deepseek-v3", "matplotlib__matplotlib-26208"),
    ("deepseek-v3", "scikit-learn__scikit-learn-12682"),
    ("deepseek-v3", "scikit-learn__scikit-learn-12973"),
    ("deepseek-v3", "sphinx-doc__sphinx-10449"),
    ("deepseek-v3", "sphinx-doc__sphinx-8120"),
    ("deepseek-v3", "sympy__sympy-14976"),
    ("gpt-5-mini", "astropy__astropy-7166"),
    ("gpt-5-mini", "django__django-11820"),
    ("gpt-5-mini", "django__django-15973"),
    ("gpt-5-mini", "django__django-16662"),
    ("gpt-5-mini", "matplotlib__matplotlib-24637"),
    ("gpt-5-mini", "pydata__xarray-3151"),
    ("gpt-5-mini", "scikit-learn__scikit-learn-12973"),
    ("gpt-5-mini", "sphinx-doc__sphinx-8638"),
    ("gpt-5-mini", "sympy__sympy-19346"),
    ("gpt-5-mini", "sympy__sympy-24213"),
]
def main():

    t1_result = build_phase_sequence_json(ALL_TRAJECTORIES)

    output_path = BASE_DIR / "phase_sequence.json"
    print(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(t1_result, f, indent=2)

    # task 2
    t2_result = {}
    for model_name, instance_id in ALL_TRAJECTORIES:
        if model_name not in t2_result:
            t2_result[model_name] = {}
        t2_result[model_name][instance_id] = shortcuts_backtracks_detection(model_name, instance_id)
    t2_output_path = BASE_DIR / "shortcuts_backtracks.json"
    with open(t2_output_path, "w", encoding="utf-8") as f:
        json.dump(t2_result, f, indent=2)

     # task 3
    t3_result = {}
    for model_name, instance_id in ALL_TRAJECTORIES:
        if model_name not in t3_result:
            t3_result[model_name] = {}
        t3_result[model_name][instance_id] = check_plan_compliance(model_name, instance_id)

    t3_output_path = BASE_DIR / "plan_compliance.json"
    with open(t3_output_path, "w", encoding="utf-8") as f:
        json.dump(t3_result, f, indent=2)

    # task 4
    t4_result = {}
    for model_name, _ in ALL_TRAJECTORIES:
        # Strategy is per-model, so we only need to compute it once per model
        if model_name not in t4_result:
            t4_result[model_name] = mine_shared_strategy(model_name)

    t4_output_path = BASE_DIR / "shared_strategy.json"
    with open(t4_output_path, "w", encoding="utf-8") as f:
        json.dump(t4_result, f, indent=2)

if __name__ == "__main__":
    main()