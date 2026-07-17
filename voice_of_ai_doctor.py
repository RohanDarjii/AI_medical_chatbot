import os
from pathlib import Path
from deepgram import DeepgramClient
from dotenv import load_dotenv


# Load environment variables from .env file
load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_DOCTOR_AUDIO = BASE_DIR / "doctor_response.mp3"

def convert_text_to_audio(text, audio_output_path=DEFAULT_DOCTOR_AUDIO):
    """
    Convert the given text to audio using Deepgram's text-to-speech model.
    
    Args:
        text (str): The text to convert to audio.
        audio_output_path (Path): The path where the generated audio will be saved.
    """
    api_key = os.getenv("DEEPGRAM_API_KEY")

    # Initialize Deepgram model client
    deepgram = DeepgramClient(api_key=api_key)

    # Generate audio from text using Deepgram's text-to-speech model
    audio = deepgram.speak.v1.audio.generate(
        text = text,
        model = "aura-2-amalthea-en",
        encoding = "mp3",
    )

    # Save the generated audio to a file
    audio_output_path = Path(audio_output_path)
    with open(audio_output_path, "wb") as audio_file:
        for chunks in audio:
            audio_file.write(chunks)

    return audio_output_path

def play_audio(audio_output_path):
    # Play the generated audio using the default media player
        if os.name == "nt":  # For Windows
            os.startfile(audio_output_path)
        elif os.name == "posix":  # For macOS and Linux
            os.system(f"open {audio_output_path}")  # For macOS
            # os.system(f"xdg-open {audio_output_path}")  # For Linux (uncomment if needed)    

    