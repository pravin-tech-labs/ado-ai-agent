# AI GitHub PR Agent

An AI-powered Python application that automates the Git and GitHub Pull Request workflow using Large Language Models (LLMs).

The agent analyzes repository changes, generates feature branch names, creates commit messages, and prepares pull request descriptions using AI.

## Key Features

- Automated Git repository inspection.
- User-controlled selection of changed files.
- AI-generated feature branch names.
- Automated staging and committing using GitPython.
- AI-generated commit messages.
- Automated push to GitHub.
- AI-generated pull request titles and descriptions.
- GitHub Pull Request creation through the GitHub API.
- Support for Ollama (local LLM) and OpenAI (cloud LLM).
- Modular architecture with automated test coverage.

## Technology Stack

- Python
- GitPython
- GitHub REST API
- Ollama / OpenAI
- Pytest
- Loguru

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/pravin-tech-labs/ado-ai-agent.git
cd ado-ai-agent
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

**Windows PowerShell:**

```powershell
.venv\Scripts\Activate.ps1
```

**Linux / macOS:**

```bash
source .venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

## AI Provider Configuration

The AI GitHub PR Agent supports two LLM providers:

- **Ollama:** Runs an LLM locally on your machine.
- **OpenAI:** Uses the OpenAI API.

Create a `.env` file in the project root directory.

### Option 1: Ollama (Local LLM)

```env
LLM_PROVIDER=ollama
OLLAMA_MODEL=llama3.2
OLLAMA_BASE_URL=http://localhost:11434
OPENAI_API_KEY=
```

Make sure Ollama is installed and running, and the configured model is available locally.

### Option 2: OpenAI (Cloud LLM)

```env
LLM_PROVIDER=openai
OPENAI_API_KEY=your_openai_api_key
```

Replace `your_openai_api_key` with your own API key.

**Security:** Never commit your `.env` file or expose your API key. Keep `.env` in `.gitignore`.

## Usage

1. Make sure your GitHub repository is configured with the appropriate remote.
2. Ensure your GitHub authentication is configured.
3. Configure your preferred AI provider in the `.env` file.
4. Activate your virtual environment.
5. Run the agent:

```bash
python run_agent.py
```

6. Enter a description of the changes you want to automate.
7. Review the changed files and select which files should be included.
8. The AI agent will execute the remaining workflow.

### Automated Workflow

1. Inspect the Git repository.
2. Identify changed files.
3. Allow the user to select files.
4. Generate a feature branch name using AI.
5. Create the feature branch.
6. Stage the selected files.
7. Generate a commit message using AI.
8. Commit and push the changes.
9. Generate the pull request title and description using AI.
10. Create a GitHub Pull Request.

The agent displays progress messages during execution and returns the created Pull Request URL.

## Running Tests

The project uses Pytest for automated unit and integration testing.

Run the complete test suite:

```bash
pytest -q
```

Run tests for a specific module:

```bash
pytest -q tests/test_agent.py
```

Run tests with detailed output:

```bash
pytest -v
```

The test suite covers:

- Agent workflow and decision-making.
- Git operations.
- AI-generated branch names and commit messages.
- AI-generated pull request content.
- GitHub API integration.
- Error handling and workflow validation.

The project uses mocks and test fixtures to validate functionality without requiring actual GitHub pull requests during unit tests.

## GitHub Configuration

The agent requires GitHub authentication to retrieve repository information and create pull requests.

Add the following variables to your `.env` file:

```env
GITHUB_TOKEN=your_github_personal_access_token
GITHUB_REPOSITORY=owner/repository
```

### GitHub Personal Access Token

Create a GitHub Personal Access Token with the required repository permissions.

For a fine-grained token, configure:
- Repository access: Select your target repository.
- Contents: Read access.
- Pull requests: Read and write access.
- Metadata: Read access.

Replace the placeholder values with your actual configuration.

**Important:**
- Never commit your GitHub token.
- Configure Git authentication separately for pushing changes.
- Keep your `.env` file private.


## Project Structure

```text
ado-ai-agent/
|
|-- agent/
|   |-- actions.py
|   |-- agent.py
|   |-- branch_name_generator.py
|   |-- commit_message_generator.py
|   |-- decision_engine.py
|   |-- decision_parser.py
|   |-- git_change_summarizer.py
|   |-- prompts.py
|   |-- pr_description_generator.py
|   |-- pr_description_prompt_builder.py
|   |-- __init__.py
|
|-- config/
|   |-- settings.py
|   |-- __init__.py
|
|-- models/
|   |-- agent_state.py
|   |-- ai_decision.py
|   |-- git_status.py
|   |-- pr_content.py
|   |-- pr_request.py
|   |-- __init__.py
|
|-- services/
|   |-- __init__.py
|
|-- tests/
|   |-- conftest.py
|   |-- test_agent.py
|   |-- test_ai_decision.py
|   |-- test_branch_name_generator.py
|   |-- test_branch_name_prompt.py
|   |-- test_commit_message_generator.py
|   |-- test_commit_message_prompt_builder.py
|   |-- test_decision_engine.py
|   |-- test_decision_parser.py
|   |-- test_github_api_client.py
|   |-- test_github_pr_tool.py
|   |-- test_git_change_summarizer.py
|   |-- test_git_tool.py
|   |-- test_llm_factory.py
|   |-- test_llm_tool.py
|   |-- test_ollama_llm_tool.py
|   |-- test_openai_llm_tool.py
|   |-- test_prompts.py
|   |-- test_pr_description_generator.py
|   |-- test_pr_request.py
|   |-- test_pr_tool.py
|   |-- __init__.py
|
|-- tools/
|   |-- github_api_client.py
|   |-- github_pr_tool.py
|   |-- git_tool.py
|   |-- llm_factory.py
|   |-- llm_tool.py
|   |-- ollama_llm_tool.py
|   |-- openai_llm_tool.py
|   |-- pr_tool.py
|   |-- __init__.py
|
|-- utils/
|   |-- logger.py
|   |-- __init__.py
|
|-- .env.example
|-- .gitignore
|-- app.py
|-- run_agent.py
|-- requirements.txt
|-- README.md
```

### Main Components

- **agent/** - Core AI agent workflow, decision-making, branch naming, commit message generation and PR content generation.
- **config/** - Application and environment configuration.
- **models/** - Data models for agent state, AI decisions, Git status and pull request content.
- **services/** - Service package.
- **tools/** - Git operations, GitHub API integration and LLM provider implementations.
- **tests/** - Automated unit and integration tests.
- **utils/** - Logging utilities.
- **run_agent.py** - Main application entry point.
- **requirements.txt** - Python dependencies.
- **.env.example** - Sample environment configuration.