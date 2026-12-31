import sys

from agent.agent import Agent


agent = Agent(repo_path=".")

task_description = "Automate the end-to-end GitHub PR workflow"

try:
    pr_url = agent.run_workflow(task_description)

    print("\nWorkflow completed successfully!")
    print(f"Pull Request URL: {pr_url}")

except Exception as error:
    print(f"\nWorkflow failed: {error}")
    sys.exit(1)
