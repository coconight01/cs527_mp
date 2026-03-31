from pathlib import Path
import json
from graph_analysis.analyzer import TrajectoryGraphAnalyzer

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


def collect_graph_metrics(model_name: str, instance_id: str) -> dict:
    graph_file = Path(__file__).parent / "graphs" / f"{model_name}-{instance_id}.json"
    with open(graph_file) as f:
        graph_data = json.load(f)
    analyzer = TrajectoryGraphAnalyzer(graph_data)
    metrics = analyzer.get_metric_dict()
    loc_summary = analyzer.get_localization_summary()
    return {
        "NodeCount": metrics["node_count"],
        "TempEdgeCount": metrics["exec_edge_count"],
        "LoopCount": metrics["loop_count"],
        "AvgLoopLength": metrics["avg_loop_length"],
        "StructuralEdgeCount": metrics["hier_edge_count"],
        "StructuralBreadth": loc_summary["max_view_span"],
    }


def detect_inefficiency_patterns(model_name: str, instance_id: str) -> dict:
    graph_file = Path(__file__).parent / "graphs" / f"{model_name}-{instance_id}.json"
    with open(graph_file) as f:
        graph_data = json.load(f)
    analyzer = TrajectoryGraphAnalyzer(graph_data)
    loc_summary = analyzer.get_localization_summary()
    patch_summary = analyzer.get_patch_summary()
    pattern_flags = {
        # from patch summary
        "repeat_failed_edit": patch_summary["repeat_failed_edit"],
        "flip_flop": patch_summary["flip_flop"],
        "abandonment": patch_summary["abandonment"],
        # from localisation summary
        "scroll_behavior": loc_summary["scroll_behavior"],
        "back_and_forth_switch": loc_summary["back_and_forth_switch"],
        "zoom_out": loc_summary["zoom_out"],
    }
    return {
        "Status": graph_data["graph"]["resolution_status"],
        "Patterns": [name for name, detected in pattern_flags.items() if detected],
    }


if __name__ == "__main__":
    # task 2
    task2 = {"gpt-5-mini": {}, "deepseek-v3": {}}
    for model, inst_id in ALL_TRAJECTORIES:
        task2[model][inst_id] = collect_graph_metrics(model, inst_id)
    with open("./graph_metrics.json", "w") as fo:
        json.dump(task2, fo, indent=2)

    # task 3
    task3 = {"gpt-5-mini": {}, "deepseek-v3": {}}
    for model, inst_id in ALL_TRAJECTORIES:
        task3[model][inst_id] = detect_inefficiency_patterns(model, inst_id)
    with open("./inefficiency_patterns.json", "w") as fo:
        json.dump(task3, fo, indent=2)
