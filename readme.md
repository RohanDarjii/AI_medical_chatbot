# 🩺 AI Medical Skin Care Assistant

An end-to-end AI-powered medical assistant that accepts **text, voice, images, and videos** to provide general skin-care information.

The application uses a simple frontend built with:

* HTML
* CSS
* Vanilla JavaScript

The backend is built using FastAPI and connects to Groq and Deepgram for multimodal AI processing.

> **Medical Disclaimer:**
> This project is intended only for educational and research purposes. It does not diagnose medical conditions and does not replace consultation with a licensed healthcare professional.

---

## 🚀 Features

* Ask medical questions using text
* Record voice directly from the browser
* Upload existing audio recordings
* Upload skin images
* Upload short videos
* Extract a representative image frame from uploaded videos
* Convert patient speech into text
* Analyze skin images using a multimodal AI model
* Generate a short general medical explanation
* Convert the AI response into speech
* Play the generated doctor response in the browser
* Responsive frontend for desktop and mobile
* FastAPI REST API backend
* Secure API key handling using environment variables

---

## 🏗️ System Architecture

```text
                         User
                           │
          ┌────────────────┼────────────────┐
          │                │                │
        Text             Voice          Image/Video
          │                │                │
          └────────────────┼────────────────┘
                           │
                 HTML, CSS, JavaScript
                           │
                 multipart/form-data
                           │
                     FastAPI API
                           │
          ┌────────────────┼────────────────┐
          │                │                │
       Audio            Image            Video
          │                │                │
   Groq Whisper     Image Processing    OpenCV
          │                │          Frame Extraction
          └────────────────┼────────────────┘
                           │
              Combined Patient Information
                           │
                Groq Llama Vision Model
                           │
              General Medical Information
                           │
                 Deepgram Text-to-Speech
                           │
                Text and Audio Response
                           │
                    Browser Frontend
```

---

## 🧠 AI Services Used

### Groq Vision Model

The application uses Groq to analyze patient text together with an uploaded image.

Default model:

```text
meta-llama/llama-4-scout-17b-16e-instruct
```

The model is used for:

* Visual skin observation
* Image understanding
* Patient question analysis
* General skin-care information
* Safety-focused recommendations

The system prompt prevents the model from presenting its output as a confirmed medical diagnosis.

---

### Groq Speech-to-Text

The application uses Groq Whisper to convert patient audio into text.

Default model:

```text
whisper-large-v3
```

It is used for:

* Microphone transcription
* Uploaded audio transcription
* Combining spoken and typed patient questions

---

### Deepgram Text-to-Speech

Deepgram converts the generated medical response into audio.

Default voice model:

```text
aura-2-amalthea-en
```

The generated audio is saved as an MP3 file and returned to the browser.

---

## 🛠️ Technology Stack

### Frontend

* HTML5
* CSS3
* Vanilla JavaScript
* Fetch API
* FormData API
* MediaRecorder API

### Backend

* Python
* FastAPI
* Uvicorn
* Groq Python SDK
* Deepgram Python SDK
* OpenCV
* Pillow
* python-dotenv
* Pydub
* SpeechRecognition

---

## 📂 Project Structure

```text
AI_medical_chatbot/
│
├── backend/
│   ├── main.py
│   ├── brain_of_doctor.py
│   ├── voice_of_patient.py
│   ├── voice_of_ai_doctor.py
│   ├── generated_audio/
│   ├── requirements.txt
│   ├── .env
│   └── .env.example
│
├── frontend/
│   ├── index.html
│   ├── styles.css
│   ├── script.js
│   └── assets/
│
├── .gitignore
├── README.md
└── LICENSE
```

---

## 🔄 Application Workflow

### 1. Patient Input

The patient can provide:

* A typed question
* A recorded voice message
* An uploaded audio file
* A skin image
* A short video

At least one text or audio input and one visual input should be provided.

---

### 2. Voice Recording

The frontend uses the browser's `MediaRecorder` API.

```javascript
const stream = await navigator.mediaDevices.getUserMedia({
    audio: true
});

const recorder = new MediaRecorder(stream);
```

When the recording stops, the audio is converted into a `Blob`.

```javascript
const audioBlob = new Blob(audioChunks, {
    type: "audio/webm"
});
```

The audio blob is then added to a `FormData` request.

---

### 3. Request Submission

The frontend creates a multipart request.

```javascript
const formData = new FormData();

formData.append("patient_text", patientText);

if (imageFile) {
    formData.append("image", imageFile);
}

if (videoFile) {
    formData.append("video", videoFile);
}

if (audioBlob) {
    const audioFile = new File(
        [audioBlob],
        "patient-recording.webm",
        {
            type: "audio/webm"
        }
    );

    formData.append("audio", audioFile);
}
```

The request is sent to FastAPI.

```javascript
const response = await fetch(
    "http://127.0.0.1:8000/api/consult",
    {
        method: "POST",
        body: formData
    }
);
```

Do not manually set the `Content-Type` header when using `FormData`.

The browser automatically generates the correct multipart boundary.

---

### 4. Speech Transcription

If audio is included, the backend calls:

```python
convert_audio_to_text(audio_file_path)
```

Groq Whisper converts the audio into text.

The transcript is combined with the typed patient question.

```text
Typed Question + Voice Transcript
```

---

### 5. Image Processing

Uploaded images are:

* Opened using Pillow
* Resized to a maximum size
* Converted to JPEG
* Encoded as Base64
* Sent to the Groq vision model

Example processing:

```python
image = Image.open(filepath)

image.thumbnail((1024, 1024))

buffer = BytesIO()

image.convert("RGB").save(
    buffer,
    format="JPEG",
    quality=75
)
```

---

### 6. Video Processing

The Groq vision model does not directly analyze the complete video.

When a patient uploads a video, OpenCV extracts a representative frame.

```text
Uploaded Video
      ↓
OpenCV reads video
      ↓
Middle frame selected
      ↓
Frame saved as JPG
      ↓
Frame sent to Groq vision model
```

Example:

```python
capture = cv2.VideoCapture(str(video_path))

frame_count = int(
    capture.get(cv2.CAP_PROP_FRAME_COUNT)
)

capture.set(
    cv2.CAP_PROP_POS_FRAMES,
    frame_count // 2
)

success, frame = capture.read()
```

The extracted image is then used for visual analysis.

---

### 7. AI Medical Response

The backend calls:

```python
brain_of_doctor(
    patient_text=combined_text,
    image_filepath=image_path,
    video_filepath=video_path
)
```

The AI model receives:

* Patient question
* Audio transcript
* Uploaded image or video frame
* Medical safety instructions

The response is limited to a short, natural explanation.

---

### 8. Text-to-Speech

The generated response is passed to:

```python
convert_text_to_audio(doctor_response)
```

Deepgram generates an MP3 audio file.

```python
audio = deepgram.speak.v1.audio.generate(
    text=text,
    model="aura-2-amalthea-en",
    encoding="mp3"
)
```

The generated audio is saved inside:

```text
backend/generated_audio/
```

---

### 9. API Response

FastAPI returns a JSON response.

```json
{
    "patient_text": "I have had these pimples for two weeks.",
    "doctor_response": "The image shows several visible raised red spots that may benefit from gentle skin care.",
    "audio_url": "/audio/doctor_response_abcd1234.mp3"
}
```

---

### 10. Frontend Result Display

The frontend displays:

* The processed patient question
* The AI-generated medical information
* An audio player containing the doctor response

Example:

```javascript
doctorResponseElement.textContent =
    result.doctor_response;

doctorAudio.src =
    `http://127.0.0.1:8000${result.audio_url}`;
```

---

## 📡 API Endpoint

### Consultation Endpoint

```http
POST /api/consult
```

Request type:

```text
multipart/form-data
```

### Request Parameters

| Parameter      | Type   | Required                |
| -------------- | ------ | ----------------------- |
| `patient_text` | String | Text or audio required  |
| `audio`        | File   | Text or audio required  |
| `image`        | File   | Image or video required |
| `video`        | File   | Image or video required |

### Example Successful Response

```json
{
    "patient_text": "What can help reduce these visible pimples?",
    "doctor_response": "The image shows several visible red bumps. Gentle cleansing and avoiding harsh products may help, but consult a dermatologist if the condition persists or worsens.",
    "audio_url": "/audio/doctor_response_8d2c1.mp3"
}
```

### Example Error Response

```json
{
    "detail": "Upload a skin image or a video."
}
```

---

## 🔐 Environment Variables

Create a file named:

```text
backend/.env
```

Add:

```env
GROQ_API_KEY=your_groq_api_key
DEEPGRAM_API_KEY=your_deepgram_api_key
GROQ_MODEL=meta-llama/llama-4-scout-17b-16e-instruct
WHISPER_MODEL=whisper-large-v3
```

Never upload the `.env` file to GitHub.

Create a safe example file:

```text
backend/.env.example
```

```env
GROQ_API_KEY=your_groq_api_key
DEEPGRAM_API_KEY=your_deepgram_api_key
GROQ_MODEL=meta-llama/llama-4-scout-17b-16e-instruct
WHISPER_MODEL=whisper-large-v3
```

---

## 🚫 Recommended `.gitignore`

```gitignore
# Environment files
.env
.env.*
!.env.example

# Python
venv/
.venv/
__pycache__/
*.pyc
*.pyo
*.pyd

# Generated files
generated_audio/
recorded_audio.mp3
doctor_response.mp3

# Operating system
.DS_Store
Thumbs.db

# IDE
.vscode/
.idea/

# Logs
*.log
```

If an API key was previously committed, revoke it and generate a new one.

---

## 📦 Backend Installation

Go to the backend folder.

```bash
cd backend
```

Create a virtual environment.

```bash
python3 -m venv venv
```

Activate it on macOS or Linux.

```bash
source venv/bin/activate
```

Activate it on Windows.

```bash
venv\Scripts\activate
```

Install the dependencies.

```bash
pip install -r requirements.txt
```

---

## 📋 Backend Requirements

Example `requirements.txt`:

```text
fastapi
uvicorn[standard]
python-multipart
groq
deepgram-sdk
python-dotenv
Pillow
opencv-python
SpeechRecognition
pydub
PyAudio
```

---

## 🍎 macOS Additional Setup

Install PortAudio for microphone support.

```bash
brew install portaudio
```

Install PyAudio.

```bash
pip install pyaudio
```

Install FFmpeg for audio conversion.

```bash
brew install ffmpeg
```

---

## ▶️ Run the Backend

From the backend folder:

```bash
uvicorn main:app --reload
```

The backend will run at:

```text
http://127.0.0.1:8000
```

FastAPI documentation:

```text
http://127.0.0.1:8000/docs
```

Health check endpoint:

```text
http://127.0.0.1:8000/health
```

---

## 🌐 Run the Frontend

The frontend does not require React, Node.js, npm, or Vite.

You can open `frontend/index.html` directly in the browser.

However, using a small local server is recommended.

Go to the frontend folder.

```bash
cd frontend
```

Start a Python server.

```bash
python3 -m http.server 5500
```

Open:

```text
http://127.0.0.1:5500
```

You can also use the Live Server extension in Visual Studio Code.

---

## 🔗 CORS Configuration

The frontend and backend run on different ports.

Frontend:

```text
http://127.0.0.1:5500
```

Backend:

```text
http://127.0.0.1:8000
```

FastAPI must allow the frontend origin.

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)
```

For production, replace development origins with the actual frontend domain.

---

## 🖥️ Frontend Files

### `index.html`

Responsible for:

* Page structure
* Text input
* File upload fields
* Microphone buttons
* Image preview
* Video preview
* Result section
* Audio player

### `styles.css`

Responsible for:

* Responsive layout
* Colors
* Buttons
* Cards
* Upload areas
* Mobile design
* Loading animation
* Error messages

### `script.js`

Responsible for:

* Microphone recording
* Image and video previews
* Form validation
* API communication
* Loading state
* Error handling
* AI result rendering
* Audio playback

---

## 🧪 Testing the Backend

Before connecting the frontend, test the API directly.

Open:

```text
http://127.0.0.1:8000/docs
```

Select:

```text
POST /api/consult
```

Click:

```text
Try it out
```

Add:

* Patient text
* Image or video
* Optional audio file

Then execute the request.

If the endpoint works in Swagger but not in the frontend, check:

* CORS configuration
* Backend URL in `script.js`
* Browser console errors
* FastAPI terminal errors
* File size and file type
* Environment variables

---

## 🧪 Example Use Cases

* General acne information
* Visible redness description
* Skin irritation support
* Rash-related educational information
* Mole observation support
* Dry-skin care guidance
* Voice-based medical assistant demonstration
* Healthcare AI research
* Multimodal AI experimentation
* Telemedicine prototype

---

## ⚠️ Important Limitations

* The system does not provide a confirmed medical diagnosis.
* Image quality strongly affects the AI output.
* Lighting and camera angle may affect visible details.
* Video is analyzed through extracted frames.
* The current implementation uses one representative video frame.
* The AI response may be incomplete or incorrect.
* The project should not be used for emergency medical situations.
* Patient images and recordings should not be stored without consent.
* Production deployment requires stronger privacy and security controls.

---

## 🔒 Security Considerations

Before using the application in production:

* Do not expose API keys in frontend JavaScript
* Store all API keys only in the backend
* Validate uploaded file types
* Limit uploaded file size
* Add authentication
* Add rate limiting
* Use HTTPS
* Delete temporary files
* Avoid storing patient images unnecessarily
* Encrypt sensitive data
* Add privacy consent
* Add request logging without storing medical content
* Follow GDPR requirements when processing personal data
* Use secure cloud storage when files must be retained

---

## 🏥 Medical Safety Design

The assistant is instructed to:

* Avoid confirmed diagnoses
* Describe only visible observations
* Provide general educational information
* Recommend professional evaluation where appropriate
* Avoid giving unsafe medication instructions
* Encourage urgent care for emergency symptoms

Possible emergency warning signs include:

* Breathing difficulty
* Severe facial swelling
* Rapidly spreading rash
* High fever with rash
* Severe pain
* Signs of serious allergic reaction

---

## 🔮 Future Improvements

* Multiple video frame analysis
* Real-time webcam analysis
* Multilingual voice input
* Multilingual text-to-speech
* Patient authentication
* Secure consultation history
* Doctor dashboard
* Dermatologist appointment booking
* PDF medical summary generation
* Medical knowledge-base RAG
* Database integration
* PostgreSQL support
* User feedback system
* Cloud file storage
* Docker support
* CI/CD pipeline
* AWS deployment
* Azure deployment
* Logging and monitoring
* Rate limiting
* Role-based access control
* GDPR consent management
* Automatic deletion of patient files
* Streaming AI responses
* Progressive Web App support

---

## 🚀 Production Deployment Architecture

```text
                       User Browser
                            │
                         HTTPS
                            │
                     Nginx Web Server
                            │
          ┌─────────────────┴─────────────────┐
          │                                   │
   Static HTML/CSS/JS                   FastAPI Backend
                                              │
                                    Groq and Deepgram APIs
                                              │
                                       Generated Audio
```

Possible deployment platforms:

### Frontend

* GitHub Pages
* Netlify
* Vercel
* AWS S3
* Nginx

### Backend

* Render
* Railway
* Fly.io
* AWS EC2
* AWS ECS
* Azure App Service
* Google Cloud Run

---

## 📄 License

This project is available under the MIT License.

You may use, modify, and distribute the project according to the terms of the license.

---

## 🙏 Acknowledgements

* Groq for fast AI inference
* Meta for the Llama model
* Deepgram for speech generation
* FastAPI for the backend framework
* OpenCV for video frame extraction
* Pillow for image processing
* Whisper for speech recognition

---

## ⭐ Support

If you find this project useful, consider giving the repository a star on GitHub.

Contributions, suggestions, and improvements are welcome.
