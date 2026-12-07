import os
from mistralai.client import Mistral
from mistralai.client.errors import SDKError
from gtts import gTTS
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("MISTRAL_API_KEY")

if not api_key:
    raise ValueError("Mistral API key not found. Check your .env file.")

client = Mistral(api_key = api_key)

def gen_story(topic):
    try:
        response = client.chat.complete(
            model = "mistral-small-latest",
            messages = [
                {
                    "role" : "system",
                    "content" : ("You are a creative storyteller. "
                        "Create an interesting, educational and "
                        "easy-to-understand story of about 200-300 words.")
                },
                {
                    "role" : "user",
                    "content" : f"Write a story about: {topic}"
                }
            ]
        )
        story = response.choices[0].message.content
        if not story:
            raise RuntimeError("Mistral returned an empty story.")
        return story
    except SDKError as error:
        status_code = getattr(error, "status_code", None)
        if status_code == 402:
            raise RuntimeError(
                "Mistral API access failed with HTTP 402: the API key is valid "
                "but has no available subscription or API budget. Add credits or "
                "enable API billing in your Mistral account."
            ) from error
        raise RuntimeError(f"Mistral API request failed: {error}") from error

def gen_tts(story):

    tts = gTTS(text = story, lang = "en")
    tts.save("my_story.mp3")

def main():
    topic = input("give topic:")
    try:
        story = gen_story(topic)
        with open("my_story.txt", "w", encoding="utf-8") as file:
            file.write(story)
        gen_tts(story)
    except (RuntimeError, OSError) as error:
        print(f"\nError: {error}")
        return

    print("\nYour personal storyteller is ready!")
    print("Files created:")
    print("1. my_story.txt")
    print("2. my_story.mp3")

if __name__ == "__main__":
    main()