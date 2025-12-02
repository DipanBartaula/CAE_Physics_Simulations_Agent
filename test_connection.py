import openai
from config.config import Config

def test_connection():
    # Print configuration for debugging
    print("Testing Azure OpenAI connection...")
    print(f"Endpoint: {Config.AZURE_OPENAI_ENDPOINT}")
    print(f"API Version: {Config.AZURE_OPENAI_API_VERSION}")
    print(f"Deployment: {Config.AZURE_OPENAI_DEPLOYMENT}")

    # Initialize the client
    client = openai.AzureOpenAI(
        api_key=Config.AZURE_OPENAI_API_KEY,
        api_version=Config.AZURE_OPENAI_API_VERSION,
        azure_endpoint=Config.AZURE_OPENAI_ENDPOINT
    )

    try:
        # Test a simple completion
        response = client.chat.completions.create(
            model=Config.AZURE_OPENAI_DEPLOYMENT,
            messages=[{"role": "user", "content": "Say hello!"}]
        )
        print("\nConnection successful!")
        print("Response:", response.choices[0].message.content)
    except Exception as e:
        print("\nConnection failed with error:")
        print(str(e))

if __name__ == "__main__":
    test_connection()