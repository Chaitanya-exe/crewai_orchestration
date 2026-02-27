## Importing libraries and files

from pathlib import Path
import re
from typing import Optional, Dict
from pypdf import PdfReader
from dotenv import load_dotenv
load_dotenv()

from crewai_tools.tools.serper_dev_tool.serper_dev_tool import SerperDevTool
from crewai.tools import tool

## Creating search tool
search_tool = SerperDevTool()

def read_file(path: str) -> str:
    """Tool to read data from a pdf file from a path

        Args:
            path (str, optional): Path of the pdf file. Defaults to 'data/sample.pdf'.

        Returns:
            str: Full Financial Document file
        """
        
    file_path = Path(path).resolve()

    # Validate file existence
    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    if not file_path.is_file():
        raise ValueError(f"Provided path is not a file: {file_path}")

    try:
        reader = PdfReader(str(file_path))
    except Exception as e:
        raise RuntimeError(f"Failed to read PDF file: {e}")

    extracted_text = []

    for page in reader.pages:
        try:
            text = page.extract_text()
            if text:  
                extracted_text.append(text)
        except Exception:

            continue

    full_text = "\n".join(extracted_text)


    full_text = re.sub(r'\n{2,}', '\n', full_text)      
    full_text = re.sub(r'[ \t]{2,}', ' ', full_text)    
    full_text = full_text.strip()

    return full_text


## Creating custom pdf reader tool
@tool("FinancialDocumentTool")
def read_data_tool(path: str) -> str:
    """Tool to read data from a pdf file from a path

        Args:
            path (str, optional): Path of the pdf file. Defaults to 'data/sample.pdf'.

        Returns:
            str: Full Financial Document file
    """
    return read_file(path=path)
    
## Creating Investment Analysis Tool
@tool("InvestmentAnalysisTool")
def analyze_investment_tool(path: str) -> dict:
    """
    Extract structured investment-relevant financial metrics from a quarterly
    financial report document.

    This tool performs deterministic parsing of financial statement tables and
    summary sections to extract key quantitative metrics required for investment
    analysis. It does NOT perform scoring, interpretation, sentiment analysis,
    forecasting, or investment recommendations.
    """


    def extract_table_metric(content: str, label: str) -> Dict[str, Optional[float]]:
        pattern = rf"{label}\s+([\d,]+)\s+([\d,]+)\s+([\d,]+)\s+([\d,]+)\s+([\d,]+)\s+(-?\d+)%"
        match = re.search(pattern, content, re.IGNORECASE)

        if not match:
            return {"value": None, "yoy_percent": None}

        latest_value = float(match.group(5).replace(",", ""))
        yoy_percent = float(match.group(6))

        return {
            "value": latest_value,
            "yoy_percent": yoy_percent
        }

    def extract_single_value(content: str, label: str) -> Optional[float]:
        pattern = rf"{label}.*?([\d,]+)\s*$"
        matches = re.findall(pattern, content, re.IGNORECASE | re.MULTILINE)

        if not matches:
            return None

        return float(matches[-1].replace(",", ""))

    content = read_file(path) or ""

    content = re.sub(r"[ \t]{2,}", " ", content)
    content = re.sub(r"\n{2,}", "\n", content)

    total_revenue = extract_table_metric(content, "Total revenues")
    operating_income = extract_table_metric(content, "Income from operations")
    free_cash_flow = extract_table_metric(content, "Free cash flow")

    margin_match = re.search(
        r"Operating margin\s+[\d\.]+%\s+[\d\.]+%\s+[\d\.]+%\s+[\d\.]+%\s+([\d\.]+)%",
        content,
        re.IGNORECASE
    )
    operating_margin = float(margin_match.group(1)) if margin_match else None

    net_income = extract_table_metric(
        content,
        r"Net income attributable to common stockholders \(GAAP\)"
    )

    cash_balance = extract_table_metric(
        content,
        "Cash, cash equivalents and investments"
    )


    total_assets = extract_single_value(content, "Total assets")
    total_liabilities = extract_single_value(content, "Total liabilities")
    total_equity = extract_single_value(content, "Total stockholders' equity")

    operating_cash_flow = extract_table_metric(
        content,
        "Net cash provided by operating activities"
    )

    capex = extract_table_metric(
        content,
        "Capital expenditures"
    )

    return {
        "financial_summary": {
            "total_revenue": total_revenue,
            "operating_income": operating_income,
            "operating_margin_percent": operating_margin,
            "net_income_gaap": net_income,
            "free_cash_flow": free_cash_flow,
            "cash_and_investments": cash_balance,
        },
        "balance_sheet": {
            "total_assets": total_assets,
            "total_liabilities": total_liabilities,
            "total_equity": total_equity,
        },
        "cash_flow": {
            "operating_cash_flow": operating_cash_flow,
            "capital_expenditures": capex,
        }
    }

## Creating Risk Assessment Tool
@tool("RiskAssessmentTool")
def risk_assessment_tool(path: str) -> dict:
    """
    Deterministically extracts quantitative and qualitative risk indicators
    from a financial report document.

    This tool performs structured extraction only.
    It does NOT classify, score, or interpret risk.
    """


    def extract_yoy_metric(content: str, label: str) -> Optional[float]:
        pattern = rf"{label}.*?(-?\d+)%"
        match = re.search(pattern, content, re.IGNORECASE)
        return float(match.group(1)) if match else None

    def extract_margin(content: str) -> Optional[float]:
        match = re.search(
            r"Operating margin\s+[\d\.]+%\s+[\d\.]+%\s+[\d\.]+%\s+[\d\.]+%\s+([\d\.]+)%",
            content,
            re.IGNORECASE
        )
        return float(match.group(1)) if match else None

    def extract_balance_value(content: str, label: str) -> Optional[float]:
        pattern = rf"{label}.*?([\d,]+)\s*$"
        matches = re.findall(pattern, content, re.IGNORECASE | re.MULTILINE)
        return float(matches[-1].replace(",", "")) if matches else None

    def extract_table_metric(content: str, label: str) -> Optional[float]:
        pattern = rf"{label}\s+([\d,]+)\s+([\d,]+)\s+([\d,]+)\s+([\d,]+)\s+([\d,]+)"
        match = re.search(pattern, content, re.IGNORECASE)
        return float(match.group(5).replace(",", "")) if match else None

    content = read_file(path) or ""
    content = re.sub(r"[ \t]{2,}", " ", content)
    content = re.sub(r"\n{2,}", "\n", content)

    lower_content = content.lower()


    quantitative = {
        "revenue_yoy_percent": extract_yoy_metric(content, "Total revenues"),
        "operating_income_yoy_percent": extract_yoy_metric(content, "Income from operations"),
        "free_cash_flow_yoy_percent": extract_yoy_metric(content, "Free cash flow"),
        "operating_margin_percent": extract_margin(content),
        "total_liabilities": extract_balance_value(content, "Total liabilities"),
        "total_assets": extract_balance_value(content, "Total assets"),
        "total_equity": extract_balance_value(content, "Total stockholders' equity"),
        "inventory": extract_balance_value(content, "Inventory"),
        "operating_cash_flow": extract_table_metric(content, "Net cash provided by operating activities"),
        "capital_expenditures": extract_table_metric(content, "Capital expenditures"),
    }

    RISK_KEYWORDS = [
        "tariff",
        "regulatory",
        "regulation",
        "supply chain",
        "competition",
        "macroeconomic",
        "foreign exchange",
        "uncertain",
        "risk",
        "liquidity"
    ]

    keyword_counts = {
        keyword.replace(" ", "_"): lower_content.count(keyword)
        for keyword in RISK_KEYWORDS
    }

    qualitative = {
        "forward_looking_section_present": "forward-looking statements" in lower_content,
        "keyword_counts": keyword_counts
    }


    return {
        "quantitative_risk_indicators": quantitative,
        "qualitative_risk_indicators": qualitative
    }


@tool("VerificationTool")
def verify_financial_doc(file_path: str) -> dict:
        """
        verifies whether a document resembles a structured
        financial report by extracting structural indicators.

        args-
            file_path(str): path of the file uploaded by the user
        
        returns-
            dict: a structured summary of the content containing keywords, sections detected and currency patterns
            
        """
        
        file_path:Path = Path(file_path).resolve()

        if not file_path.is_file():
            return {
                "is_financial": False,
                "confidence": "Low",
                "reason": "File does not exist.",
                "matched_keywords": [],
                "currency_indicators_found": 0
            }
        
        try:
            content = read_file(path=file_path)
        except Exception as e:
            return {
                "is_financial": False,
                "confidence": "Low",
                "reason": f"Error reading file: {str(e)}",
                "matched_keywords": [],
                "currency_indicators_found": 0
            }
        
        if not content or len(content.strip()) == 0:
            return {
                "is_financial": False,
                "confidence": "Low",
                "reason": "File is empty.",
                "matched_keywords": [],
                "currency_indicators_found": 0
            }
        
        content = content.lower()

        FINANCIAL_SECTIONS = [
            "financial summary",
            "financial statements",
            "balance sheet",
            "statement of operations",
            "statement of cash flows",
            "cash flow",
            "income statement"
        ]

        detected_sections = [
            section for section in FINANCIAL_SECTIONS
            if section in content
        ]

        currency_pattern = r"(\$[\d,]+|\d+\s?(usd|inr|eur|gbp))"
        currency_matches = re.findall(currency_pattern, content)

        is_valid = (
            len(detected_sections) > 0 and
            len(currency_matches) > 5
        )

        return {
            "is_valid_financial_document": is_valid,
            "file_exists": True,
            "is_empty": False,
            "detected_sections": detected_sections,
            "currency_pattern_count": len(currency_matches)
        }