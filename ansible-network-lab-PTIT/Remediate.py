import subprocess

def run_remediation_playbook(host: str, trigger_name: str):
    try:
        # Gọi Ansible Playbook, truyền tham số host và tên lỗi qua --extra-vars
        cmd = [
            "ansible-playbook",
            "-i", "inventory/hosts.yaml",
            "playbook/remediate_link_failure.yaml",
            "--limit", host,
            "--extra-vars", f"target_host={host} alert_reason='{trigger_name}'"
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        return True, result.stdout
    except subprocess.CalledProcessError as e:
        return False, e.stderr