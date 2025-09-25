## Importing libraries and files
from crewai import Task

from agents import financial_analyst, verifier, investment_advisor,risk_assessor
from tools import search_tool, FinancialDocumentTool,InvestmentTool, RiskTool, IntentVerificationTool


## Creating a task to verify if the document is financial related
verification = Task(
    description=(
        "Use the `IntentVerificationTool` to extract text from the document at '{path}'. "
        "Analyze the content to determine whether it is a financial document. "
        "Then return an object of type `IntentVerificationToolOutput` with: "
        "- `is_valid` (true/false for financial relevance), "
        "- `summary` (a short summary of the reasoning), "
        "- `file_content` (the processed text here)."
    ),
    expected_output="An `IntentVerificationToolOutput` object.",
    agent=verifier,
    tools=[IntentVerificationTool()],
    async_execution=False
)

## Creating a task to help solve user's query
analyze_financial_document = Task(
    description=(
        "Using the verified the file content: {verification.file_content} provided by the verifier, perform a detailed financial analysis using the `FinancialDocumentTool` only if the verifier says it's a financial document. "
        "If it's not a financial document then tell than only.Extract key metrics like total revenue, net profit, and liabilities based on the content of the financial document."
    ),
    expected_output="A detailed summary of the financial analysis.",
    agent=financial_analyst,
    context=[verification],
    tools=[FinancialDocumentTool(),search_tool],
    async_execution=False
)

## Creating an investment analysis task
investment_analysis = Task(
    description="Using the verified the file content: {verification.file_content} provided by the verifier, perform a detailed financial analysis using the `InvestmentTool` only if the verifier says it's a financial document. "
    "If it's not a financial document then say it's not one and skip it or else give a detailed investment analysis based on the financial data.\n\
    Recommend investment products keeping in mind what the financials show.",

    expected_output="""List investment advice:
- Incorporating relation between financial numbers and stock picks
- Include some relevant investment strategies
- Suggest some investment products based on financial ratios
- Include regulatory compliance""",

    context=[verification],
    agent=investment_advisor,
    async_execution=False,
    tools=[InvestmentTool(),search_tool],
)

## Creating a risk assessment task
risk_assessment = Task(
    description="Using the verified the file content: {verification.file_content} provided by the verifier, perform a detailed financial analysis using the `RiskTool` only if the verifier says it's a financial document. "
    "If it's not a financial document then say it's not one and skip it or else create some risk analysis, based on the financial document.\n\
    Not everything needs extreme risk management, it should depend on the actual financial status.\n\
    Follow regulatory compliance",

    expected_output="""Create an risk assessment:
- Recommend investment strategies for everyone keeping in mind their financial status
- Make up hedging strategies based on financial ratios 
- Include fine risk guidelines
- Suggest risk models that helps resolve risk issues
- Include risk targets with realistic timelines""",
    context=[verification],
    agent=risk_assessor,
    async_execution=False,
    tools=[RiskTool(),search_tool],
)
