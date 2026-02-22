
import os
import asyncio
from dotenv import load_dotenv
from groq import AsyncGroq

async def main():
    load_dotenv()
    api_key = os.getenv("GROQ_API_KEY")
    print(f"API Key present: {bool(api_key)}")
    if not api_key:
        print("Error: GROQ_API_KEY not found.")
        return

    client = AsyncGroq(api_key=api_key)
    try:
        print("Sending request to Groq...")
        completion = await client.chat.completions.create(
            messages=[{"role": "user", "content": "Hi"}],
            model="llama-3.3-70b-versatile",
        )
        print(f"Response: {completion.choices[0].message.content}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(main())
