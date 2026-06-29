from transaction_agent import analyze_transaction

print("Starting analysis...")

transaction = """
Customer: Rahul
Amount: 500000 INR
Country: Cayman Islands
"""

result = analyze_transaction(transaction)

print("Analysis complete!")
print(result)