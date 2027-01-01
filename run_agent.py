
import sys

from agent.agent import Agent


def main():
    print("\n===================================")
    print("       AI GitHub PR Agent")
    print("===================================\n")

    task_description = input(
        "Describe the changes you want to automate: "
    ).strip()

    if not task_description:
        print("\nTask description cannot be empty.")
        sys.exit(1)

    agent = Agent(repo_path=".")

    try:
        pr_url = agent.run_workflow(task_description)

        print("\nWorkflow completed successfully!")
        print(f"Pull Request URL: {pr_url}")

    except Exception as error:
        print(f"\nWorkflow failed: {error}")
        sys.exit(1)


if __name__ == "__main__":
    main()
