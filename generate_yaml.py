import os
import yaml
import copy


def load_yaml(file_path):
    with open(file_path, "r") as file:
        return yaml.safe_load(file)


def write_yaml(file_path, data):
    with open(file_path, "w") as file:
        yaml.dump(data, file, default_flow_style=False, sort_keys=False)


def set_nested_value(data, path, value):
    keys = path.split(".")
    current = data

    for key in keys[:-1]:
        if key not in current or not isinstance(current[key], dict):
            current[key] = {}
        current = current[key]

    current[keys[-1]] = value


def apply_updates(base_data, updates):
    result = copy.deepcopy(base_data)

    for path, value in updates.items():
        set_nested_value(result, path, value)

    return result



env_input = input("Enter environment(s) (example: dev or dev,qa,pf_dev): ").strip()
selected_envs = [env.strip() for env in env_input.split(",") if env.strip()]

services_root = "services"
env_values_root = "env-values"

if not selected_envs:
    print("No environments provided.")
    exit()


services = [
    service for service in os.listdir(services_root)
    if os.path.isdir(os.path.join(services_root, service))
]

print("\nServices Found:")
print(services)


for env_name in selected_envs:
    env_file = os.path.join(env_values_root, f"{env_name}-values.yaml")

    if not os.path.exists(env_file):
        print(f"\nSkipping environment '{env_name}' - values file not found.")
        continue

    env_data = load_yaml(env_file) or {}
    common_updates = env_data.get("common", {})
    service_updates_map = env_data.get("services", {})

    print(f"\nProcessing environment: {env_name}")

    
    for service in services:
        service_folder = os.path.join(services_root, service)

        
        yaml_files = [
            f for f in os.listdir(service_folder)
            if f.endswith(".yaml") and os.path.isfile(os.path.join(service_folder, f))
        ]

        if not yaml_files:
            print(f"Skipping {service} - no dummy yaml found in service folder")
            continue

        if len(yaml_files) > 1:
            print(f"Skipping {service} - multiple yaml files found in service folder, keep only one dummy yaml")
            continue

        dummy_file = os.path.join(service_folder, yaml_files[0])

        base_yaml = load_yaml(dummy_file)

        
        updated_yaml = apply_updates(base_yaml, common_updates)

       
        service_updates = service_updates_map.get(service, {})
        updated_yaml = apply_updates(updated_yaml, service_updates)

       
        output_folder = os.path.join(service_folder, "k8s", "helm-charts")
        os.makedirs(output_folder, exist_ok=True)

        output_file = os.path.join(output_folder, f"{env_name}_{service}.yaml")

        write_yaml(output_file, updated_yaml)

        print(f"Generated -> {output_file}")

print("\nTask 2 YAML generation completed successfully.")