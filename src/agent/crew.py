import os

from crewai import Agent, Crew, LLM, Process, Task
from crewai.agents.agent_builder.base_agent import BaseAgent
from crewai.project import CrewBase, agent, crew, task

# Override with the MODEL env var, e.g. bedrock/us.amazon.nova-lite-v1:0 on AWS AgentCore.
DEFAULT_MODEL = "openai/gpt-4o-mini"


def build_llm() -> LLM:
    """LLM used by every agent; override with the MODEL env var."""
    return LLM(model=os.getenv("MODEL", DEFAULT_MODEL), temperature=0.3)


@CrewBase
class AgentCrew:
    """Research + reporting crew."""

    agents: list[BaseAgent]
    tasks: list[Task]

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    @agent
    def researcher(self) -> Agent:
        return Agent(
            config=self.agents_config["researcher"],  # type: ignore[index]
            llm=build_llm(),
            verbose=True,
        )

    @agent
    def reporting_analyst(self) -> Agent:
        return Agent(
            config=self.agents_config["reporting_analyst"],  # type: ignore[index]
            llm=build_llm(),
            verbose=True,
        )

    @task
    def research_task(self) -> Task:
        return Task(
            config=self.tasks_config["research_task"],  # type: ignore[index]
        )

    @task
    def reporting_task(self) -> Task:
        return Task(
            config=self.tasks_config["reporting_task"],  # type: ignore[index]
            output_file=os.getenv("REPORT_PATH", "report.md"),
        )

    @crew
    def crew(self) -> Crew:
        """Creates the research + reporting crew."""
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
