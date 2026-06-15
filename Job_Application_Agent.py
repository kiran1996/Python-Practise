import os
from dotenv import load_dotenv
from openai import OpenAI
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

agent = {
    "name": "AI Seek Application Update Agent",
    "description": "This agent is responsible for updating the AI Seek application with the latest features and improvements.",
    "role": "Job Application Agent",
    "goal": "Find top jobs associated with the resume and apply for it."
}

tools = {"job_search": "A tool to search for jobs based on the resume and preferences.", "application_submission": "A tool to submit job applications with the updated resume and cover letter."}
memory = []

def run_agent(goal):
    plan = plan_steps(goal)
    for step in plan:
        result = execute(step, tools)
        memory.append(result)
    return summarize(memory) 