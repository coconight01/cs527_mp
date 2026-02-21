import json
from pathlib import Path

def get_step_five():
    # 使用你提供的路径
    base_dir = Path("/home/dyh/github_work/CS527JBR-Team-5/milestone1/Trajectories")
    # 严格遵循作业要求的输出文件夹名
    output_dir = Path("/home/dyh/github_work/CS527JBR-Team-5/milestone1/inspector_txt")
    output_dir.mkdir(parents=True, exist_ok=True)

    for traj_path in base_dir.rglob("*.traj"):
        # 识别模型
        path_str = str(traj_path).lower()
        model = "gpt-5-mini" if "gpt" in path_str else "deepseek-v3"
        instance_id = traj_path.stem

        try:
            with open(traj_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # 根据你提供的结构：数据在 "trajectory" 键下
            steps = data.get("trajectory", [])
            
            if len(steps) >= 5:
                s5 = steps[4] # 第 5 步
                # 提取字段，注意处理可能存在的空值
                thought = s5.get('thought') or ""
                action = s5.get('action') or ""
                observation = s5.get('observation') or ""

                content = f"THOUGHT:\n{thought}\n\nACTION:\n{action}\n\nOBSERVATION:\n{observation}\n"
                
                # 命名格式：{model}-{instance_id}.txt
                output_file = output_dir / f"{model}-{instance_id}.txt"
                with open(output_file, "w", encoding="utf-8") as out_f:
                    out_f.write(content)
                print(f"✅ 已提取: {output_file.name}")
            else:
                print(f"⚠️ {instance_id} 步数不足 5 步 (当前: {len(steps)})")
        except Exception as e:
            print(f"❌ 处理 {instance_id} 时出错: {e}")

if __name__ == "__main__":
    get_step_five()