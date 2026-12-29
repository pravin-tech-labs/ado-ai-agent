
from agent.agent import Agent

agent = Agent(repo_path=".")

# Inspect repository
agent.inspect_repository()

# Generate commit message and commit staged changes
commit_message = agent.commit_changes()

print(f"\nGenerated commit message: {commit_message}")
print("Changes committed successfully!")
