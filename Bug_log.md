# General Structure for every documented bug
- File: where the bug was found
- Line(s): approximate location
- Bug Description: what was wrong
- Impact: what it broke / why it matters
- Fix: what I did to solve it (code snippet if needed)
- Notes: extra thoughts (e.g., performance/security implications)

## Bug-1
- File: server/agents.py
- Line(s): Line 7
- Bug Description: Wrong import path, Code used from crewai.agents import Agent but Agnet lives in crewai.
- Impact: Import Error -> backend couldn't start
- Fix: from crewai import Agent
- Notes: NA

## Bug-2
- File: server/tools.py
- Line(s): Line 7
- Bug Description: Wrong import path, Code used from crewai_tools.tools.serper_dev_tool import SerperDevTool but SerperDevTool lives in crewai_tools.
- Impact: Import Error -> backend couldn't start
- Fix: from crewai_tools import SerperDevTool
- Notes: NA

## Bug-3
- File: server/agents.py
- Line(s): Line 14
- Bug Description: llm wasn't defined and just had -> llm = llm
- Impact: Logical error, backend couldn't start
- Fix: We created llm from crewai -> llm = LLM()
- Notes: We also handled for the case if we don't have an API Key for the LLM.


## Bug-4
- File: server/task.py
- Line(s): Line 8 - Task creation
- Bug Description: Passed function reference to tools instead of a BaseTool instance or dict
- Impact: Pydantic validation error -> backend crashes
- Fix: byt using this only tools=[FinancialDocumentTool()]
- Notes: NA

## Bug-5
- File: server/tools.py
- Line(s): Line 8 - Task creation
- Bug Description: Financial Document Tool wasn't inheriting BaseTool and BaseModel to be considered as Tools in Crewai
- Impact: Pydantic validation error -> backend crashes
- Fix: Inherited and declared BaseModel class in tools.py along with implementing the _run method and declaring necessary argtypes 
- Notes: NA