## Importing libraries and files
from crewai import Task

from agents import financial_analyst, verifier, investment_advisor, risk_assessor
from tools import search_tool, analyze_investment_tool, risk_assessment_tool, verify_financial_doc

## Creating a task to help solve user's query
analyze_financial_document = Task(
    description="""
Analyze the provided financial document whose file path is {file_path} in response to the user's query: {query}.

Instructions:
1. Base your analysis strictly on the contents of the provided document.
2. Do not fabricate data, risks, URLs, or recommendations.
3. Do not use external sources unless explicitly required.
4. If requested information is not available in the document, clearly state that it is unavailable.
5. Keep the response factual, structured, and professional.
""",

    expected_output="""
Provide a structured response in the following format:

Summary:
- Concise explanation addressing the user's query.

Key Financial Insights:
- Bullet points derived strictly from document data.

Identified Risks (if explicitly supported by the document):
- Bullet points. If none are stated, write: "No explicit risks identified in the document."

Notes:
- Mention any missing or insufficient data relevant to the query.
""",

    agent=financial_analyst,
    async_execution=False,
)

## Creating an investment analysis task
investment_analysis = Task(
    description="""
Review the provided financial document whose path is {file_path} and respond to the user's query: {query}.

Instructions:
1. Provide investment insights only if supported by the document’s financial data.
2. Do not recommend specific financial products unless clearly justified by the document.
3. Avoid speculation, exaggeration, or unrelated market trends.
4. If insufficient data exists to make investment recommendations, explicitly state this.
5. Ensure analysis is consistent with standard financial principles.
""",

    expected_output="""
Provide a structured response:

Investment Considerations:
- Evidence-based observations derived from financial data.

Potential Opportunities:
- Only include if clearly supported by the document.

Risk Factors:
- Relevant risks affecting investment decisions.

Recommendation:
- Provide a cautious, data-supported conclusion.
- If insufficient information exists, state: "Insufficient information to provide a recommendation."

Confidence Level:
- High | Medium | Low
""",

    agent=investment_advisor,
    tools=[analyze_investment_tool],
    async_execution=False,
)

## Creating a risk assessment task
risk_assessment = Task(
    description="""
Assess financial risks based strictly on the provided financial document(file_path={file_path}) and the user's query: {query}.

Instructions:
1. Identify risks explicitly supported by financial data.
2. Categorize risks appropriately (e.g., market, liquidity, operational, credit).
3. Do not exaggerate or fabricate risk scenarios.
4. If the document does not indicate significant risk, state this clearly.
5. Maintain professional and regulatory-aligned language.
""",

    expected_output="""
Provide a structured risk assessment:

Risk Categories:
- Market Risk:
- Liquidity Risk:
- Operational Risk:
- Credit Risk:

For each identified risk:
- Description
- Evidence from document
- Risk Level (Low | Moderate | High)

If risks are not identifiable from the document, state:
"No material risks explicitly identified in the provided document."
""",

    agent=risk_assessor,
    tools=[risk_assessment_tool],
    async_execution=False,
)

    
verification = Task(
    description="""
Verify whether the provided file whose file path is {file_path} is a legitimate financial document relevant to the user's query.

Instructions:
1. Carefully examine the file content.
2. Determine whether it contains financial data such as statements, reports, ratios, disclosures, or related financial information.
3. If the document is not financial in nature, clearly state that it is not a financial document.
4. Do not make assumptions or fabricate financial relevance.
""",

    expected_output="""
Provide a structured verification result:

Document Type:
- Financial Document | Not a Financial Document

Reasoning:
- Brief explanation based on document content.

Relevant Financial Elements Identified:
- List specific financial terms, sections, or data found.
- If none, state: "No financial indicators identified."
""",

    agent=verifier,
    tools=[verify_financial_doc],
    async_execution=False
)