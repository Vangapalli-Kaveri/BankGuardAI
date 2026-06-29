import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

print("Using key:", api_key[:10] + "...")

genai.configure(api_key=api_key)

try:
    model = genai.GenerativeModel("gemini-2.5-flash")

    response = model.generate_content(
        "Explain banking compliance in one sentence."
    )

    print("\nGemini Response:")
    print(response.text)

except Exception as e:
    print("\nERROR:")
    print(e)