import json
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from pathlib import Path

# 根据你们组的分配情况定义的成功案例 (Resolved)
RESOLVED_IDS = {
    "django__django-12209",
    "django__django-16662",
    "pydata__xarray-3151",
    "scikit-learn__scikit-learn-12973",
    "sympy__sympy-24213"
}

def count_steps(model_name: str, instance_id: str) -> int:
    """
    提取轨迹步数。路径为当前目录下的 ./Trajectories/
    """
    # 路径改为单点 ./Trajectories
    traj_path = Path(f"./Trajectories/{model_name}/{instance_id}.traj")
    
    try:
        with open(traj_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            # 统计 trajectory 列表的长度
            return len(data.get("trajectory", []))
    except Exception as e:
        print(f"读取 {instance_id} 失败: {e}")
        return 0

def plot_violin(plot_data_list):
    """
    生成小提琴图，包含中位数实线和平均值虚线，不含竖线。
    """
    df = pd.DataFrame(plot_data_list)
    
    sns.set_theme(style="white")
    plt.figure(figsize=(6, 8))

    # 1. 绘制小提琴主体
    # inner=None 去掉内部所有默认标注（包括竖线）
    ax = sns.violinplot(
        x="Status", 
        y="Steps", 
        data=df, 
        color="#86bf86", # 类似示例图的绿色
        inner=None, 
        order=["Success", "Failure"]
    )

    # 2. 手动绘制横线标注
    for i, status in enumerate(["Success", "Failure"]):
        subset = df[df["Status"] == status]["Steps"]
        if not subset.empty:
            median_val = subset.median()
            mean_val = subset.mean()
            
            # 绘制中位数（横实线）
            plt.hlines(y=median_val, xmin=i-0.2, xmax=i+0.2, color="black", linewidth=2.5, label='Median' if i==0 else "")
            plt.text(i+0.22, median_val, f'{median_val:.1f}', va='center', fontweight='bold')
            
            # 绘制平均值（横虚线）
            plt.hlines(y=mean_val, xmin=i-0.2, xmax=i+0.2, color="black", linestyle="--", linewidth=1.5, label='Mean' if i==0 else "")
            plt.text(i+0.22, mean_val, f'{mean_val:.1f}', va='center', color="#333333")

    # 3. 细节调整
    plt.title("Trajectory Step Distribution", fontsize=14)
    plt.ylabel("Iterations", fontsize=12)
    plt.xlabel("") 
    sns.despine() # 移除上方和右侧边框

    plt.tight_layout()
    plt.savefig("./milestone1/number_of_steps.jpeg", dpi=300)
    print("✅ 成功生成带实线/虚线标注的图表: number_of_steps.jpeg")

def main():
    # 严格按照要求的 JSON 结构
    results_json = {
        "gpt-5-mini": {},
        "deepseek-v3": {}
    }
    
    plot_records = []
    
    # 遍历当前目录下的 Trajectories 文件夹
    base_path = Path("./Trajectories")
    models = ["gpt-5-mini", "deepseek-v3"]
    
    for model in models:
        model_dir = base_path / model
        if not model_dir.exists():
            continue
            
        for traj_file in model_dir.glob("*.traj"):
            instance_id = traj_file.stem
            steps = count_steps(model, instance_id)
            
            # 写入结果 JSON
            results_json[model][instance_id] = steps
            
            # 判定成功或失败
            status = "Success" if instance_id in RESOLVED_IDS else "Failure"
            plot_records.append({
                "Status": status,
                "Steps": steps
            })

    # 保存 JSON 文件
    with open("./milestone1/number_of_steps.json", "w", encoding="utf-8") as f:
        json.dump(results_json, f, indent=4)
    print("✅ 成功保存步数数据: number_of_steps.json")

    # 执行绘图
    if plot_records:
        plot_violin(plot_records)

if __name__ == "__main__":
    main()