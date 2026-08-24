import os
import cohere
from dotenv import load_dotenv

# Load .env
load_dotenv()

api_key = os.getenv("COHERE_API_KEY")

if not api_key:
    raise ValueError("COHERE_API_KEY not found in .env")

# Create Cohere client
co = cohere.ClientV2(api_key=api_key)

# Send request
response = co.chat(
    model="command-a-plus-05-2026",
    messages=[
        {
            "role": "user",
            "content": "Explain in one simple sentence what a failed payment means."
        }
    ]
)

# Find the actual text response
for content in response.message.content:

    if content.type == "text":
        print("\nCohere Response:")
        print(content.text)
        break