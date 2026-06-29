from report_agent import generate_report

transaction_result = """
Risk Level: High
Issue: Transfer to Cayman Islands
"""

document_result = """
Compliance Status: Non-Compliant
Issues:
- Missing PAN
- Missing Signature
"""

result = generate_report(
    transaction_result,
    document_result
)

print(result)