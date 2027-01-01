import sys
from pathlib import Path

from agent.agent import Agent


def main():
    print("\n===================================")
    print("       AI GitHub PR Agent")
    print("===================================\n")

    repo_path = input(
        "Enter your Git repository path: "
    ).strip().strip('"')

    if not repo_path:
        print("\nRepository path cannot be empty.")
        sys.exit(1)

    repository = Path(repo_path).expanduser()

    if not repository.exists():
        print("\nRepository path does not exist.")
        sys.exit(1)

    if not repository.is_dir():
        print("\nProvided path is not a directory.")
        sys.exit(1)

    task_description = input(
        "\nDescribe the changes you want to automate: "
    ).strip()

    if not task_description:
        print("\nTask description cannot be empty.")
        sys.exit(1)

    try:
        print("\nInitializing AI GitHub PR Agent...")

        agent = Agent(repo_path=str(repository.resolve()))

        print("\nStarting automated PR workflow...")
        print("The agent will now inspect your repository.\n")

        pr_url = agent.run_workflow(task_description)

        print("\n===================================")
        print("       Workflow Completed!")
        print("===================================")
        print(f"\nPull Request URL: {pr_url}")

    except Exception as error:
        print("\n===================================")
        print("       Workflow Failed!")
        print("===================================")
        print(f"\nError: {error}")
        sys.exit(1)


if __name__ == "__main__":
    main()
