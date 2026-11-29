from typing import Literal
from dotenv import load_dotenv
from pydantic import BaseModel
from langchain.agents import create_agent
load_dotenv()

class TestCase(BaseModel):
    title:str
    description:str
    steps:list[str]
    expected_result: str
    actual_result: str
    preconditions: list[str]
    priority: Literal["High", "Medium", "Low"]
    tags: list[str]

class TestCaseList(BaseModel):
    testcases : list[TestCase]

agent = create_agent(
     model="google_genai:gemini-flash-lite-latest",
     # model="anthropic:claude-haiku-4-5",     # optional
     system_prompt=(
        "You are a senior automation testing engineer. Always return test cases "
        "in the exact structured JSON format requested. Be detailed and professional."
    ),
    response_format=TestCaseList,
)

# FETCH from JIRA
user_story = ("As a logged-in user, I want to add items to my shopping cart "
              "so that I can purchase them later.")

result = agent.invoke({
    "messages": [{
        "role": "user",
        "content": f"Generate 2 detailed test cases for this user story: {user_story}",
    }]
})


print("=== Structured Output ===")
test_cases = result["structured_response"].testcases
for tc in test_cases:
    print(tc.model_dump_json(indent=2))

print(f"\nSuccessfully generated {len(test_cases)} test cases!")