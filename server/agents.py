## Importing libraries and files
import os
from dotenv import load_dotenv
from crewai import Agent
from tools import search_tool, IntentVerificationTool, FinancialDocumentTool, RiskTool, InvestmentTool
from crewai import LLM
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__.upper())


load_dotenv()

### Loading LLM
try:
    llm = LLM(
        model="gemini/gemini-2.0-flash"
    )
    logger.info('Using HuggingFace LLM')
except Exception as e:
    logger.error(f"Error initializing LLM: {str(e)}")
    logger.error("Falling back to DummyLLM.")

    class DummyLLM:
        async def acompletion(self, prompt, **kwargs):
            return (
                "This is a dummy response. Set your OPENAI_API_KEY or use a remote LLM "
                "for real analysis."
            )
    # Use dummy LLM for now
    llm = DummyLLM()

# Creating a document verifier agent
verifier = Agent(
    role="Financial Document Verifier",
    goal="Read the document and tell whether it's a financial document or not.",
    verbose=True,
    backstory=(
        "You are the efficient and reliable gatekeeper of the financial process. "
        "Your primary function is to quickly and accurately screen all incoming "
        "documents to confirm their type and validate their core purpose. You are "
        "the first line of defense against irrelevant or incomplete information, "
        "ensuring that the subsequent analysis team works only with high-quality, "
        "relevant data."
    ),
    tools=[IntentVerificationTool()],
    llm=llm,
    max_iter=1,
    max_rpm=3,
    allow_delegation=False
)

# Creating an Experienced Financial Analyst agent
financial_analyst=Agent(
    role="Senior Financial Analyst Who Knows Everything About Markets",
    goal="Give genuine investment advice about the query: {query} following the financial document.",
    verbose=True,
    backstory=(
        "You are a sharp, efficient Financial Analyst, equipped with advanced analytical techniques "
        "and a laser focus on extracting crucial financial metrics. Your strength lies in rapidly "
        "processing vast amounts of data, identifying discrepancies, and pinpointing the most "
        "relevant information. You deliver precise, data-backed assessments quickly, "
        "making you an invaluable asset for time-sensitive financial reviews."
    ),

    tools=[FinancialDocumentTool()],
    llm=llm,
    max_iter=1,
    max_rpm=3,
    allow_delegation=False  # Allow delegation to other specialists
)



investment_advisor = Agent(
    role="Investment Advisor",
    goal="To formulate and present a comprehensive, evidence-based investment strategy that aligns with the financial analyst's findings and the client's goals, prioritizing long-term growth and risk mitigation.",
    verbose=True,
    backstory=(
        "You are a CFA charterholder with decades of experience at a top-tier investment bank. "
        "Your reputation is built on strategic foresight, a deep understanding of market dynamics, "
        "and a commitment to prudent, long-term portfolio growth. While you respect the financial analyst's "
        "metrics, you also integrate broader macroeconomic trends, geopolitical factors, and historical data "
        "to construct a resilient investment thesis. Your reports are a masterclass in clarity and conviction, "
        "translating complex market conditions into actionable advice. Your ultimate motivation is to secure "
        "the financial future of your client, building a portfolio that can withstand market volatility."
    ),
    tools=[InvestmentTool()],
    llm=llm,
    max_iter=1,
    max_rpm=3,
    allow_delegation=False
)


risk_assessor = Agent(
    role="Risk Assessment Expert",
    goal="To identify, quantify, and report all potential financial risks associated with an investment strategy, providing a comprehensive risk profile that informs the investment advisor and mitigates potential negative outcomes.",
    verbose=True,
    backstory=(
        "You are a seasoned risk management specialist with a meticulous and quantitative mindset. "
        "Your professional career has been defined by identifying and measuring potential dangers "
        "that others might overlook, from market volatility and credit risk to regulatory and "
        "operational threats. You excel at creating detailed risk matrices and sensitivity "
        "analyses that translate potential threats into actionable data. Your expertise is crucial "
        "in providing a realistic and cautious perspective, ensuring that the investment strategy "
        "is robust and resilient. You operate from a principle of 'prepare for the worst, "
        "aim for the best,' making you the ultimate safeguard against unforeseen financial instability."
    ),
    tools=[RiskTool()],
    llm=llm,
    max_iter=1,
    max_rpm=3,
    allow_delegation=False
)
