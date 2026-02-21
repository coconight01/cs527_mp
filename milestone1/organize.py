import shutil
import os
from pathlib import Path

def organize_trajectories():
    # 1. 定义路径
    repo_root = Path("/home/dyh/github_work/CS527JBR-Team-5")
    # 原始文件的搜索起点
    search_dir = repo_root / "milestone1" / "Trajectories"
    
    # 目标摆放路径（根目录下的 Trajectories）
    target_root = repo_root / "Trajectories"

    # 递归查找所有 .traj 文件
    all_trajs = list(search_dir.rglob("*.traj"))
    print(f"📦 找到 {len(all_trajs)} 个轨迹文件，开始整理...")

    count = 0
    for traj_path in all_trajs:
        # --- 识别模型名称 ---
        path_str = str(traj_path).lower()
        if "gpt" in path_str:
            model_folder = "gpt-5-mini"
        elif "deepseek" in path_str:
            model_folder = "deepseek-v3"
        else:
            print(f"⚠️ 无法识别模型类型，跳过: {traj_path}")
            continue

        instance_id = traj_path.stem
        
        # --- 创建目标文件夹 ---
        dest_dir = target_root / model_folder
        dest_dir.mkdir(parents=True, exist_ok=True)
        
        # --- 复制并重命名文件 ---
        # 目标路径示例：Trajectories/gpt-5-mini/django__django-15973.traj
        target_file_path = dest_dir / f"{instance_id}.traj"
        
        try:
            shutil.copy2(traj_path, target_file_path)
            print(f"✅ 已移至: {model_folder}/{instance_id}.traj")
            count += 1
        except Exception as e:
            print(f"❌ 移动 {instance_id} 失败: {e}")

    print(f"\n✨ 整理完成！共处理 {count} 个文件。")
    print(f"请检查目录: {target_root}")

if __name__ == "__main__":
    organize_trajectories()