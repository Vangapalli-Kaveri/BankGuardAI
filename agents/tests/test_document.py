from document_agent import audit_document

sample_text = """
Customer Name: Rahul
PAN: Missing
Aadhaar: Present
Signature: Missing
"""

result = audit_document(sample_text)

print(result)