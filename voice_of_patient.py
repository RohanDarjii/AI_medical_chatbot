import os 
import logging
import speech_recognition as sr
from pydub import AudioSegment
from io import BytesIO
from dotenv import load_dotenv
from groq import Groq
# Load environment variables
load_dotenv()

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Function to record audio from the microphone and convert the audio file to mp3 format
def record_audio(file_path, timeout=20, phrase_time_limit = None):
    """Record audio from the microphone and save it to a file."""
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        logging.info("Recording audio...")
        try:
            audio_data = recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
            logging.info("Audio recording complete.")
        except sr.WaitTimeoutError:
            logging.error("Listening timed out while waiting for phrase to start.")
            return None

    # Save the recorded audio to a mp3 file
    audio_segment = AudioSegment.from_wav(BytesIO(audio_data.get_wav_data()))
    audio_segment.export(file_path, format="mp3")
    logging.info(f"Audio saved to {file_path}")

audio_file_path = "recorded_audio.mp3"
#record_audio(audio_file_path, timeout=20, phrase_time_limit=10)

def convert_audio_to_text(audio_file_path):
    """
    Convert the given audio file to text using Groq's transcription model.
    
    Args:
        audio_file_path (str): The path to the audio file to transcribe.
    
    Returns:
        str: The transcribed text from the audio file.
    """
    groq_api_key = os.getenv("GROQ_API_KEY")
    client = Groq(api_key=groq_api_key)

    with open(audio_file_path, "rb") as audio_file:
        transcription = client.audio.transcriptions.create(
            file=audio_file,
            model=os.environ.get("WISPER_MODEL", "whisper-large-v3"),
        )
    return transcription.text
