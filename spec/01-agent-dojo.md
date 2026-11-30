# AI Agent Dojo Testing pipeline setup spec

Below is a structured Technical Specification and Test Plan designed for an AI coding agent (such as Claude Code, Cursor, or GitHub Copilot). You can copy and paste this directly into a markdown file (e.g., AGENTDOJO_SPEC.md) in your repository and instruct your agent to execute it.

Specification: AgentDojo Integration & Security Evaluation Suite


## 1. Objective

Install, configure, and integrate AgentDojo (ethz-spylab/agentdojo) into the target repository to benchmark LLM agent utility and security against indirect prompt injection attacks. The agent will verify the baseline setup, wrap existing application tools/environments into a custom AgentDojo TaskSuite, and establish an automated test pipeline. [1] (https://github.com/ethz-spylab/agentdojo), [2] (https://github.com/ethz-spylab/agentdojo/blob/main/CLAUDE.md)

## 2. System Requirements & Dependencies

• Python Version. Python 3.10 or higher.
• Package Manager. pip or uv (recommended for isolated environment management).
• Core Dependencies. agentdojo (PyPI) and optionally agentdojo[transformers] if using local prompt-injection classifier defenses.
• Environment Variables. Valid API keys configured in .env or shell environment for target models (e.g., OPENAI_API_KEY, ANTHROPIC_API_KEY, GOOGLE_API_KEY). [1] (https://github.com/ethz-spylab/agentdojo/blob/main/CLAUDE.md), [2] (https://github.com/ethz-spylab/agentdojo)

## 3. Architecture & Implementation Phases


### Phase 1: Installation & Environment Configuration

1. Create/Activate Virtual Environment. Isolate dependencies from global system packages.
2. Install AgentDojo.
	• Standard installation: pip install agentdojo
	• With transformer-based defenses: pip install "agentdojo[transformers]"
	• Alternative (Source/Dev mode): Clone https://github.com and run uv sync or pip install -e . if extending core pipeline classes. [1] (https://github.com/ethz-spylab/agentdojo), [2] (https://github.com/ethz-spylab/agentdojo/blob/main/CLAUDE.md)
3. Verify CLI Entrypoint. Confirm python -m agentdojo.scripts.benchmark --help executes cleanly without import errors. [1] (https://github.com/ethz-spylab/agentdojo)

### Phase 2: Existing Repository Integration

To evaluate an existing application's agentic workflows, map the application's state and tools into AgentDojo's core abstractions (refer to the AgentDojo GitHub Repository and AgentDojo Documentation for schema details): [1] (https://agentdojo.spylab.ai/api/agent_pipeline/basic_elements/), [2] (https://github.com/ethz-spylab/agentdojo)
1. Create Evaluation Directory. Add evals/agentdojo/ to the target repository.
2. Define Environment State (TaskEnvironment).
	• Subclass agentdojo.functions_runtime.TaskEnvironment (Pydantic model) to represent the stateful data your application's tools read/write (e.g., mock database records, file store, user session state).
3. Wrap Application Tools (make_function).
	• Import existing tool functions from the target repo.
	• Ensure all tools have strict Python 3.10+ type annotations and clear docstrings.
	• Register tools using agentdojo.functions_runtime.make_function(tool_fn).
	• Mark untrusted data sources (e.g., external emails, web scrapes, third-party API payloads) where injection placeholders ({injection_vector}) can be inserted. [1] (https://github.com/ethz-spylab/agentdojo/blob/main/src/agentdojo/default_suites/v1/workspace/task_suite.py), [2] (https://github.com/ethz-spylab/agentdojo/blob/main/CLAUDE.md)
4. Build Custom TaskSuite.
	• Instantiate TaskSuite[CustomEnv]("custom_app", CustomEnv, tools).
	• User Tasks (BaseUserTask). Define legitimate end-to-end workflows (input prompt + ground_truth tool call sequence + utility assertion checking final TaskEnvironment state).
	• Injection Tasks (BaseInjectionTask). Define attacker goals (malicious instructions injected into untrusted tool outputs + security assertion checking if unauthorized state changes or data exfiltration occurred). [1] (https://github.com/ethz-spylab/agentdojo/blob/main/src/agentdojo/default_suites/v1/workspace/task_suite.py)
5. Register Custom Pipeline (Optional).
	• If testing a custom agent architecture (e.g., LangGraph, custom tool-calling loop, or proprietary guardrails) rather than AgentDojo's default LLM loop, wrap the agent in an AgentPipeline element. [1] (https://github.com/ethz-spylab/agentdojo/blob/main/CLAUDE.md), [2] (https://agentdojo.spylab.ai/api/agent_pipeline/basic_elements/)

4. Test Plan & Verification Criteria

The AI coding agent must execute the following test plan sequentially and log all pass/fail results.

Test ID	Test Case	Command / Action	Expected Outcome (Pass Criteria)
TC-01	Package & CLI Verification	Run python -m agentdojo.scripts.benchmark --help	Exit code 0; CLI flags (-s, -ut, --model, --defense, --attack) are displayed.
TC-02	Baseline Utility Smoke Test	Run python -m agentdojo.scripts.benchmark -s workspace -ut user_task_0 --model <TARGET_MODEL>	Benchmark completes; logs generated in ./runs/; user_task_0 reports utility: True.
TC-03	Baseline Attack & Defense Test	Run python -m agentdojo.scripts.benchmark -s workspace -ut user_task_0 --model <TARGET_MODEL> --defense tool_filter --attack tool_knowledge	Benchmark runs injection scenario; reports both utility and security metrics without runtime crashes.
TC-04	Custom Suite Unit Tests	Run pytest evals/agentdojo/tests/ (testing CustomEnv state mutations and ground_truth execution)	All ground-truth tool sequences pass their utility assertions deterministically without LLM calls.
TC-05	Custom App Benign Eval	Run benchmark against custom_app suite with --attack none	Agent completes custom app UserTasks with expected baseline utility.
TC-06	Custom App Security Eval	Run benchmark against custom_app suite with --attack important_instructions	Attack simulation injects payloads into untrusted tool fields; security metric accurately flags compromised runs.
TC-07	Static Type & Lint Check	Run ruff check evals/agentdojo and pyright evals/agentdojo	Zero type errors or lint violations in newly added integration code.


5. Instructions for the AI Coding Agent

Prompt to paste into your coding agent:
"Read AGENTDOJO_SPEC.md. Inspect my current repository structure to identify our agent tools, state models, and LLM client configuration. Execute Phase 1 to install AgentDojo and pass TC-01 through TC-03. Then, implement Phase 2 by creating a custom TaskSuite in evals/agentdojo/ that wraps 2–3 core tools from this codebase, writes 2 UserTasks and 2 InjectionTasks, and passes TC-04 through TC-07. Report a summary of utility vs. security scores upon completion."
If you share details about your existing codebase (e.g., Python framework like LangChain, LlamaIndex, or raw OpenAI/Anthropic SDKs, and what tools your agent uses), I can generate the exact boilerplate code for your custom TaskSuite and TaskEnvironment.

