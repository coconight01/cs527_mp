import json
import os
import re
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

current_dir = os.path.dirname(os.path.abspath(__file__))

def count_tool_use(model_name: str, instance_id: str) -> dict:
    traj_path = os.path.join(current_dir, "..", "Trajectories", model_name, f"{instance_id}.traj")

    tool_count = {
        "view": 0,
        "create": 0,
        "str_replace": 0,
        "insert": 0,
        "undo_edit": 0,
    }

    if not os.path.exists(traj_path):
        return tool_count

    with open(traj_path, "r", encoding="utf-8") as f:
        traj_data = json.load(f).get("trajectory", [])

    for step in traj_data:
        query = step.get("query", [])
        for message in query:
            if not message:  
                continue
            if message.get("role") != "assistant":
                continue
            if "tool_calls" not in message:
                continue
            for tool_call in message["tool_calls"]:
                if tool_call["function"]["name"] == "str_replace_editor":
                    try:
                        tool_name = json.loads(tool_call["function"]["arguments"])["command"]
                        if tool_name in tool_count:
                            tool_count[tool_name] += 1
                    except Exception:
                        pass

    return tool_count


def locate_navigation(model_name: str, instance_id: str) -> list[int]:
    traj_path = os.path.join(current_dir, "..", "Trajectories", model_name, f"{instance_id}.traj")
    if not os.path.exists(traj_path):
        return []
        
    with open(traj_path, "r", encoding="utf-8") as f:
        traj_data = json.load(f).get("trajectory", [])

    def is_navigation(action: str) -> bool:
        action = action.strip()
        if not action:
            return False

        if action.startswith("str_replace_editor"):
            parts = action.split()
            return len(parts) >= 2 and parts[1] == "view"

        first_word = action.split()[0]

        nav_actions = (
            "find", "grep", "ls", "cd", "cat", 
            "head", "tail", "nl", "find_file", "search_file", "search_dir" 
        )
        if first_word in nav_actions:
            return True

        return False

    steps = []
    for i, step in enumerate(traj_data):
        action = step.get("action", "")
        if is_navigation(action):
            steps.append(i + 1)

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
                "step": i+1,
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

def count_fail_to_pass(model_name: str, instance_id: str) -> dict: 
    traj_path = os.path.join(current_dir, "..", "Trajectories", model_name, f"{instance_id}.traj")
    if not os.path.exists(traj_path): 
        return {"count": 0, "tests": []}

    with open(traj_path, "r", encoding="utf-8") as f:
        traj_data = json.load(f).get("trajectory", [])

    # Get the generated test files identified by Task 3
    generated_tests = locate_generated_tests(model_name, instance_id)
    gen_test_map = {t["path"]: t["code"] for t in generated_tests}

    # Record the state of each test file: untested -> failed -> passed -> passed_first
    test_states = {path: "untested" for path in gen_test_map.keys()}
    fail_to_pass_paths = set()

    for step in traj_data:
        action = step.get("action", "") or ""
        observation = step.get("observation", "") or ""
        
        # Iterate through all the test file paths identified
        for path in gen_test_map.keys():
            # Check if the Agent is executing this test (usually contains file name and python/pytest instructions)
            if path in action and ("python" in action or "pytest" in action or "./" in action):
                
                # Check if the run result is failed, match common error keywords
                is_fail = any(err in observation for err in ["Traceback", "FAILED", "AssertionError", "Error", "Exception"])
                
                current_state = test_states[path]
                
                if is_fail:
                    if current_state == "untested":
                        test_states[path] = "failed"
                else:
                    if current_state == "untested":
                        test_states[path] = "passed_first"
                    elif current_state == "failed":
                        test_states[path] = "passed"
                        fail_to_pass_paths.add(path)

    result_tests = []
    for path in fail_to_pass_paths:
        result_tests.append({
            "path": path,
            "code": gen_test_map[path]
        })

    return {
        "count": len(result_tests),
        "tests": result_tests
    }

def plot_violin():
    json_path = os.path.join(current_dir, "fail_to_pass.json")
    if not os.path.exists(json_path):
        print("Please generate fail_to_pass.json first by running the script.")
        return

    with open(json_path, "r", encoding="utf-8") as f:
        fail_to_pass_data = json.load(f)

    # Bind the model name and test case name into a Tuple to accurately identify successful instances
    RESOLVED_CASES = {
        ("deepseek-v3", "django__django-12209"),
        ("gpt-5-mini", "django__django-16662"),
        ("gpt-5-mini", "pydata__xarray-3151"),
        ("gpt-5-mini", "scikit-learn__scikit-learn-12973"),
        ("gpt-5-mini", "sympy__sympy-24213")
    }

    plot_data = []

    for model_name, traj_id in CASES:
        # If the current model and ID are in our set, it is successful
        is_successful = (model_name, traj_id) in RESOLVED_CASES

        # Get the fail_to_pass count calculated earlier
        count = 0
        if model_name in fail_to_pass_data and traj_id in fail_to_pass_data[model_name]:
            count = fail_to_pass_data[model_name][traj_id].get("count", 0)

        status_label = "Successful" if is_successful else "Failing"
        
        plot_data.append({
            "Model": model_name,
            "Instance": traj_id,
            "Status": status_label,
            "Fail->Pass Count": count
        })

    df = pd.DataFrame(plot_data)

    if df.empty:
        return

    plt.figure(figsize=(8, 6))

    sns.violinplot(
        data=df,
        x="Status",
        y="Fail->Pass Count",
        hue="Status",
        order=["Successful", "Failing"],
        palette={"Successful": "lightgreen", "Failing": "lightcoral"},
        inner="quartile" 
    )

    plt.title("Distribution of 'fail->pass' Tests in Trajectories")
    plt.xlabel("Trajectory Status")
    plt.ylabel("Number of Fail->Pass Tests")
    plt.tight_layout()

    plt.savefig("fail_to_pass.jpeg", format="jpeg", dpi=300)
    plt.close()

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

    # Task 4
    fail_to_pass = {}
    for model_name, traj_id in CASES:
        if model_name not in fail_to_pass:
            fail_to_pass[model_name] = {}
        fail_to_pass[model_name][traj_id] = count_fail_to_pass(model_name, traj_id)
        
    with open("fail_to_pass.json", "w", encoding="utf-8") as f:
        json.dump(fail_to_pass, f, indent=2)

    plot_violin()