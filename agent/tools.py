import subprocess

def ensure_podman_machine():
    """Start podman machine if it's not already running."""
    result = subprocess.run(
        ["podman", "machine", "inspect", "--format", "{{.State}}"],
        capture_output=True, text=True
    )
    if "running" not in result.stdout.lower():
        print("   Starting Podman machine...")
        subprocess.run(["podman", "machine", "start"], capture_output=True)

def run_code_check():
    """Check Python code for syntax errors."""
    result = subprocess.run(
        ["python", "-m", "py_compile", "app/main.py"],
        capture_output=True, text=True
    )
    if result.returncode == 0:
        return "✅ Code check passed — no syntax errors found."
    return f"❌ Code check failed:\n{result.stderr}"

def run_tests():
    """Run automated tests using pytest."""
    result = subprocess.run(
        ["python", "-m", "pytest", "app/test_main.py", "-v"],
        capture_output=True, text=True
    )
    return result.stdout + result.stderr

def build_docker():
    """Build the Podman/container image."""
    ensure_podman_machine()
    result = subprocess.run(
        ["podman", "build", "-t", "devops-demo-app", "-f", "docker/Dockerfile", "."],
        capture_output=True, text=True
    )
    if result.returncode == 0:
        return "✅ Container image built successfully."
    return f"❌ Build failed:\n{result.stderr}"

#def deploy_app():
#    """Stop old container if running, then deploy fresh one."""
#    ensure_podman_machine()
#    subprocess.run(["podman", "rm", "-f", "devops-demo"], capture_output=True)
#    result = subprocess.run(
#        ["podman", "run", "--name", "devops-demo", "-d", "devops-demo-app"],
#        capture_output=True, text=True
#    )
#    if result.returncode == 0:
#        return "✅ App deployed! Container is now running."
#    return f"❌ Deploy failed:\n{result.stderr}"


def deploy_app():
    """Stop old container if running, deploy fresh one."""
    ensure_podman_machine()
    subprocess.run(["podman", "rm", "-f", "devops-demo"],
                   capture_output=True)
    result = subprocess.run(
        ["podman", "run", "--name", "devops-demo",
         "devops-demo-app"],
        capture_output=True, text=True
    )
    if result.returncode == 0:
        output = result.stdout.strip()
        return (
            f"✅ App deployed and ran successfully.\n"
            f"App output:\n{output}"
        )
    return f"❌ Deploy failed:\n{result.stderr}"

def check_health():
    """Check if the deployed container is running."""
    result = subprocess.run(
        ["podman", "ps", "--filter", "name=devops-demo", "--format", "{{.Status}}"],
        capture_output=True, text=True
    )
    status = result.stdout.strip()
    return f"✅ Container status: {status}" if status else "⚠️ Container is not running."


def generate_report():
    """Generate a summary report of the full pipeline."""
    report = "\n📋 PIPELINE REPORT\n" + "="*40 + "\n"
    
    checks = {
        "Code Check": run_code_check(),
        "Tests":      run_tests(),
        "Health":     check_health(),
    }
    
    for name, result in checks.items():
        report += f"\n[{name}]\n{result}\n"
    
    report += "="*40
    return report


TOOLS = {
    "run_code_check":  run_code_check,
    "run_tests":       run_tests,
    "build_docker":    build_docker,
    "deploy_app":      deploy_app,
    "check_health":    check_health,
    "generate_report": generate_report,
}