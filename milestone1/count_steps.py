import json
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from pathlib import Path

RESOLVED_CASES = {
    ("deepseek-v3", "django__django-12209"),
    ("gpt-5-mini", "django__django-16662"),
    ("gpt-5-mini", "pydata__xarray-3151"),
    ("gpt-5-mini", "scikit-learn__scikit-learn-12973"),
    ("gpt-5-mini", "sympy__sympy-24213")
}

def count_steps(model_name: str, instance_id: str) -> int:
    traj_path = Path(f"./Trajectories/{model_name}/{instance_id}.traj")
    try:
        with open(traj_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            return len(data.get("trajectory", []))
    except Exception as e:
        print(f"读取 {instance_id} 失败: {e}")
        return 0

def plot_violin(plot_data_list):
    df = pd.DataFrame(plot_data_list)
    sns.set_theme(style="white")
    plt.figure(figsize=(6, 8))

    ax = sns.violinplot(
        x="Status", 
        y="Steps", 
        data=df, 
        color="#86bf86", 
        inner=None, 
        order=["Success", "Failure"],
        cut=0
    )

    for i, status in enumerate(["Success", "Failure"]):
        subset = df[df["Status"] == status]["Steps"]
        if not subset.empty:
            median_val = subset.median()
            mean_val = subset.mean()
            print(f"Status: {status}, Steps Count: {len(subset)}")
            print(subset)
            # 绘制中位数
            plt.hlines(y=median_val, xmin=i-0.2, xmax=i+0.2, color="black", linewidth=2.5)
            plt.text(i+0.22, median_val, f'{median_val:.1f}', va='center', fontweight='bold')
            
            # 绘制平均值
            plt.hlines(y=mean_val, xmin=i-0.2, xmax=i+0.2, color="black", linestyle="--", linewidth=1.5)
            plt.text(i+0.22, mean_val, f'{mean_val:.1f}', va='center', color="#333333")

    plt.title("Trajectory Step Distribution", fontsize=14)
    plt.ylabel("Iterations", fontsize=12)
    plt.xlabel("") 
    
    sns.despine() 
    plt.tight_layout()
    plt.savefig("./milestone1/number_of_steps.jpeg", dpi=300)

def main():
    results_json = {"gpt-5-mini": {}, "deepseek-v3": {}}
    plot_records = []
    base_path = Path("./Trajectories")
    models = ["gpt-5-mini", "deepseek-v3"]
    
    for model in models:
        model_dir = base_path / model
        if not model_dir.exists():
            continue
            
        for traj_file in model_dir.glob("*.traj"):
            instance_id = traj_file.stem
            steps = count_steps(model, instance_id)
            results_json[model][instance_id] = steps
            
            if (model, instance_id) in RESOLVED_CASES:
                status = "Success"
                # print(f"✅ {model} - {instance_id}: {steps} steps (Success)")
            else:
                status = "Failure"

            plot_records.append({
                "Status": status,
                "Steps": steps
            })

    output_dir = Path("./milestone1")
    output_dir.mkdir(exist_ok=True)
    with open(output_dir / "number_of_steps.json", "w", encoding="utf-8") as f:
        json.dump(results_json, f, indent=4)

    if plot_records:
        plot_violin(plot_records)

if __name__ == "__main__":
    main()