import json
import os
import re
current_dir = os.path.dirname(os.path.abspath(__file__))

def count_tool_use(model_name: str, instance_id: str) -> dict: # This cannot be changed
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
    traj_path = os.path.join(current_dir, "..", "Trajectories", model_name, f"{instance_id}.traj")
    with open(traj_path, "r", encoding="utf-8") as f:
        traj_data = json.load(f)["trajectory"]

    def is_navigation(action: str) -> bool:
        action = action.strip()
        if not action:
            return False

        if action.startswith("str_replace_editor"):
            parts = action.split()
            return len(parts) >= 2 and parts[1] == "view"

        first_word = action.split()[0]

        nav_actions = (
            "find", "grep", "ls", "cd", "cat"  # specified in Task 2 Assignment Details
            "head", "tail", "nl", "find_file", "search_file", "search_dir"  # I added these
        )
        if first_word in nav_actions:
            return True

        return False

    steps = []
    for i, step in enumerate(traj_data):
        action = step.get("action", "")
        if is_navigation(action):
            steps.append(i)

    return steps

def locate_generated_tests(model_name: str, instance_id: str) -> list:
    traj_path = os.path.join(current_dir, "..", "Trajectories", model_name, f"{instance_id}.traj")
    if not os.path.exists(traj_path): 
        return []

    with open(traj_path, "r", encoding="utf-8") as f:
        traj_data = json.load(f).get("trajectory", [])

    tests = {}
    kws = ["reproduce", "repro", "test", "debug", "validate", "verify"]

    for i, step in enumerate(traj_data):
        action = (step.get("action") or "").strip()
        thought = (step.get("thought") or "").lower()
        
        path = ""
        code = ""

        if action.startswith("str_replace_editor"):
            parts = action.split()
            if len(parts) >= 3 and parts[1] in ["create", "insert", "edit"]:
                path = parts[2].strip("'\"")

                if "--file_text" in action:
                    code = action.split("--file_text", 1)[-1].strip()
                elif "--new_str" in action:
                    code = action.split("--new_str", 1)[-1].strip()

        elif action.startswith("cat") and "<<" in action and ">" in action and ".py" in action:
            m = re.search(r'>\s*(\S+\.py)', action)
            if m:
                path = m.group(1).strip("'\"")
                lines = action.strip().split('\n')
                if len(lines) > 2:
                    code = '\n'.join(lines[1:-1]).strip()

        if not path or not path.endswith(".py"):
            continue

        is_test = any(k in path.lower() or k in thought or k in action.lower() for k in kws)
        if not is_test:
            continue

        code = code.strip("'\"").replace("\\n", "\n")

        if path not in tests:
            tests[path] = {
                "path": path,
                "step": i+1,#???  
                "code": code,
                "method_name": "",
                "test_class_name": ""
            }
        else:
            if code:
                tests[path]["code"] = code

        current_code = tests[path]["code"]
        if current_code:
            m_name = re.findall(r'def\s+(test_\w+)', current_code)
            c_name = re.findall(r'class\s+(\w*Test\w*)', current_code)
            tests[path]["method_name"] = m_name[0] if m_name else ""
            tests[path]["test_class_name"] = c_name[0] if c_name else ""

    return list(tests.values())

def task3_dump(cases):
    test_output = {}
    for model_name, traj_id in cases:
        if model_name not in test_output:
            test_output[model_name] = {}
        test_output[model_name][traj_id] = locate_generated_tests(model_name, traj_id)
    
    with open("locate_generated_tests.json", "w", encoding="utf-8") as f:
        json.dump(test_output, f, indent=2)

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

    # Task 2
    navigation = {}
    for model_name, traj_id in CASES:
        if model_name not in navigation:
            navigation[model_name] = {}
        navigation[model_name][traj_id] = locate_navigation(model_name, traj_id)
    with open("locate_navigation.json", "w", encoding="utf-8") as f:
        json.dump(navigation, f, indent=2)
        
    # Task 3
    task3_dump(CASES)

