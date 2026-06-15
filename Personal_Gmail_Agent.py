import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

agent = {
    "name": "AI Gmail agent",
    "description": "This agent is responsible for checking the emails in the Gmail account, identifying relevant emails based on predefined criteria, and triggering specific actions such as sending automated responses, categorizing emails, or extracting important information.",
    "role": "Gmail Agent",
    "goal": "Categorize incoming emails, respond to important ones, and extract key information for further processing."
}

tools = {"read_emails": read_emails, "send_response": send_response, "categorize_email": categorize_email, "extract_information": extract_information}
memory = []

def run_agent(goal):
    plan = plan_steps(goal)
    for step in plan:
        result = execute(step, tools)
        memory.append(result)
    return summarize(memory)