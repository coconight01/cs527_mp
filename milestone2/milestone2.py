import json
import os


def count_tool_use(model_name: str, instance_id: str) -> dict: # This cannot be changed
    current_dir = os.path.dirname(os.path.abspath(__file__))
    traj_path = os.path.join(current_dir, "..", "Trajectories", model_name, f"{instance_id}.traj")

    tool_count = {
        "view": 0,
        "create": 0,
        "str_replace": 0,
        "insert": 0,
        "undo_edit": 0,
    }

    with open(traj_path, "r", encoding="utf-8") as f:
        traj_data = json.load(f)["trajectory"]

    for step in traj_data:
        query = step["query"]
        for message in query:
            if not message:  # Some messages are {}
                continue
            if message["role"] != "assistant":
                continue
            if "tool_calls" not in message:
                continue
            for tool_call in message["tool_calls"]:
                if tool_call["function"]["name"] == "str_replace_editor":
                    tool_name = json.loads(tool_call["function"]["arguments"])["command"]
                    if tool_name in tool_count:
                        tool_count[tool_name] += 1

    return tool_count


def locate_navigation(model_name: str, instance_id: str) -> list[int]: # This cannot be changed
  pass

def locate_generated_tests(model_name: str, instance_id: str) -> dict: # This cannot be changed
  pass

def count_fail_to_pass(model_name: str, instance_id: str) -> dict: # This cannot be changed
  pass

def plot_violin(): # You can change the signature of this function if you want to pass in arguments
  pass

if __name__ == "__main__":

    CASES = [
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
        ("gpt-5-mini", "sympy__sympy-24213")
    ]

    # Task 1
    tool_use = {}
    for model_name, traj_id in CASES:
        if model_name not in tool_use:
            tool_use[model_name] = {}
        tool_use[model_name][traj_id] = count_tool_use(model_name, traj_id)
    with open("count_tool_use.json", "w", encoding="utf-8") as f:
        json.dump(tool_use, f, indent=2)

