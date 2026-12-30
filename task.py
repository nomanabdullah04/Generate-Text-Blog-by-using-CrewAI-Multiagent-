from crewai import Task
from agents import blog_researcher, blog_writer
from tools import source_tool

research_task = Task(
    description=(
        "Research the topic '{topic}' using the Universal Content Reader tool on "
        "these sources: {sources}. Extract key facts, definitions, comparisons, "
        "and practical takeaways."
    ),
    expected_output=(
        "A comprehensive 3-paragraph structured research report on '{topic}' "
        "referencing the inspected sources."
    ),
    tools=[source_tool],
    agent=blog_researcher,
)

write_task = Task(
    description=(
        "Using the research report on '{topic}' from the sources ({sources}), "
        "write a well-formatted Markdown blog post with headings, clear examples, "
        "and a concise summary."
    ),
    expected_output=(
        "A complete Markdown blog post summarizing '{topic}' based on the "
        "provided sources."
    ),
    tools=[source_tool],
    agent=blog_writer,
    async_execution=False,
    output_file="new-blog-post.md",
)