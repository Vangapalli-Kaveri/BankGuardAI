from regulatory_agent import check_regulation

sample_data = """
Customer: Rahul Sharma
PAN: Missing
Signature: Missing
Transaction: 500000 INR
Destination: Cayman Islands
"""

result = check_regulation(sample_data)

print(result)