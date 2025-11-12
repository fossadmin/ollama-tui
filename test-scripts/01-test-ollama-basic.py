#!/usr/bin/env python3
"""
Minimal test script to verify Ollama connection

What this script does:
1. Tests if we can connect to the Ollama service
2. Tests if we can send a message and get a response

If both tests pass, you're ready to proceed!
"""

# Import the library we need
import ollama  # This lets us talk to Ollama

def test_connection():
    """
    Test if we can connect to the Ollama service

    Returns:
        True if successful, False if not
    """
    try:
        # Try to create a client that talks to Ollama
        client = ollama.Client()

        # Ask Ollama for list of available models
        # If this works, we know the connection is good
        models = client.list()

        # If we got here, connection worked!
        print(f"✓ Connected to Ollama successfully")

        # Count how many models are available
        model_count = len(models.get('models', []))
        print(f"✓ Available models: {model_count}")

        # Show what models we have
        if model_count > 0:
            print("  Models:")
            for model in models['models']:
                print(f"    - {model['name']}")

        return True

    except Exception as e:
        # If anything went wrong, print the error
        # Exception is Python's way of handling errors
        print(f"✗ Connection failed: {e}")
        print("  Hint: Is Ollama running? Check with: systemctl status ollama")
        return False

def test_chat():
    """
    Test if we can actually chat with a model

    Returns:
        True if successful, False if not
    """
    try:
        # Create a client
        client = ollama.Client()

        print("\n✓ Testing chat functionality...")
        print("  Sending message to tinyllama...")

        # Send a simple message to the AI
        # This is like talking to ChatGPT but local
        response = client.chat(
            model='tinyllama',  # Use the small test model
            messages=[{
                'role': 'user',  # We're the user
                'content': 'Say "test successful"'  # What we want it to say
            }]
        )

        # If we got here, chat worked!
        print(f"✓ Chat is working")

        # Get the response text
        response_text = response['message']['content']

        # Print first 100 characters of response
        print(f"  Response: {response_text[:100]}")

        return True

    except Exception as e:
        # If anything went wrong, print the error
        print(f"✗ Chat failed: {e}")

        # Give helpful hints based on the error
        if "'tinyllama' not found" in str(e):
            print("  Hint: Pull the model first:")
            print("        ollama pull tinyllama")
        else:
            print("  Hint: Check if Ollama is running:")
            print("        systemctl status ollama")

        return False

# This is the main part that runs when you execute the script
if __name__ == "__main__":
    # Print a header
    print("="*50)
    print("Testing Ollama CLI components")
    print("="*50)
    print()

    # Run both tests
    connection_ok = test_connection()
    chat_ok = test_chat()

    # Print summary
    print()
    print("="*50)

    if connection_ok and chat_ok:
        print("✓ All basic tests passed!")
        print("="*50)
        print()
        print("You're ready to proceed to the next phase.")
        exit(0)  # Exit with success code
    else:
        print("✗ Tests failed!")
        print("="*50)
        print()
        print("Please fix the errors above before proceeding.")
        exit(1)  # Exit with failure code