import json
import os

def find_relevance(model_name: str, instance_id: str) -> None:
    """
    Extracts entities from the thought process of a given trajectory and saves
    the relevance mapping to a JSON file.
    """
    # 1. Set up the paths
    current_dir = os.path.dirname(os.path.abspath(__file__))
    entities_path = os.path.join(current_dir, "issue_entities.json")
    output_path = os.path.join(current_dir, "thought_entity_relevance.json")
    traj_path = os.path.join(current_dir, "..", "Trajectories", model_name, f"{instance_id}.traj")

    # 2. Read the entities from the file
    try:
        with open(entities_path, "r", encoding="utf-8") as f:
            all_entities_data = json.load(f)
    except FileNotFoundError:
        print(f"Error: {entities_path} not found. Please ensure Task 3 is completed.")
        return
    except json.JSONDecodeError:
        print(f"Error: {entities_path} is not a valid JSON file.")
        return

    # Get the entities list for the current model and instance
    entities = all_entities_data.get(model_name, {}).get(instance_id, [])

    # 3. Read the Trajectory file and match the "thought"
    matched_results = {}
    try:
        with open(traj_path, "r", encoding="utf-8") as f:
            try:
                traj_data = json.load(f)
            except json.JSONDecodeError:
                # Compatible with some JSON (jsonlines) format stored by line
                f.seek(0)
                traj_data = [json.loads(line) for line in f]
                
        # Compatible with different structures of traj file parsing step list
        steps = []
        if isinstance(traj_data, list):
            steps = traj_data
        elif isinstance(traj_data, dict):
            # Common keys containing steps
            for key in ['trajectory', 'history', 'steps']:
                if key in traj_data and isinstance(traj_data[key], list):
                    steps = traj_data[key]
                    break
            else:
                # If there are no common keys, traverse the dictionary values to find the list
                for val in traj_data.values():
                    if isinstance(val, list):
                        steps = val
                        break

        # Traverse each step (start counting from 1)
        for i, step in enumerate(steps, start=1):
            step_thought = step.get("thought", "")
            if not isinstance(step_thought, str):
                step_thought = str(step_thought)

            # Check if the extracted entities are contained in the current step's thought text
            matched_entities = [entity for entity in entities if entity in step_thought]
            matched_results[str(i)] = matched_entities

    except FileNotFoundError:
        print(f"Error: Trajectory file {traj_path} not found.")
        return

    # 4. Update and write the final results to thought_entity_relevance.json
    output_data = {}
    if os.path.exists(output_path):
        try:
            with open(output_path, "r", encoding="utf-8") as f:
                output_data = json.load(f)
        except json.JSONDecodeError:
            output_data = {} # If the file is empty or corrupted, initialize a new dictionary

    # Ensure the nested dictionary structure exists
    if model_name not in output_data:
        output_data[model_name] = {}
    
    # Write the analysis results for the current instance
    output_data[model_name][instance_id] = matched_results

    # Save the file (using indent to ensure consistency with the documentation format)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(output_data, f, indent=4)

if __name__ == "__main__":
    current_dir = os.path.dirname(os.path.abspath(__file__))
    entities_path = os.path.join(current_dir, "issue_entities.json")
    output_path = os.path.join(current_dir, "thought_entity_relevance.json")

    # Clear the old output file before running to avoid data residue
    if os.path.exists(output_path):
        os.remove(output_path)

    print("Start reading issue_entities.json...")
    
    if not os.path.exists(entities_path):
        print("Error: issue_entities.json not found!")
    else:
        with open(entities_path, "r", encoding="utf-8") as f:
            entities_data = json.load(f)

        # Automatically traverse all models and instance_ids in Task 3
        count = 0
        for model_name, instances in entities_data.items():
            for instance_id in instances.keys():
                print(f"Processing: [{model_name}] -> {instance_id}")
                find_relevance(model_name, instance_id)
                count += 1
        
        print(f"\nProcessing completed! Processed {count} trajectories.")
        print(f"Results generated in: {output_path}")