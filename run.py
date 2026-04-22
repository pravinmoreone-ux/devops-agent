from agent.agent import run_agent

print("=" * 50)
print("   Agentic AI DevOps Demo (Podman Edition)")
print("=" * 50)
print()
print("Example tasks you can type:")
print("  • check my code")
print("  • run the tests")
print("  • build the container image")
print("  • deploy the app")
print("  • run the full pipeline: check code, run tests, build, deploy, then check health")
print()

task = input("👉 Enter your task: ")
run_agent(task)