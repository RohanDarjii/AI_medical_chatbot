from pathlib import Path
import uuid

from flask import Flask, jsonify, render_template, request, send_from_directory
from werkzeug.utils import secure_filename

from ai_doctor import brain_of_doctor
from voice_of_ai_doctor import convert_text_to_audio
from voice_of_patient import convert_audio_to_text


BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "uploads"
GENERATED_AUDIO_DIR = BASE_DIR / "static" / "generated"
ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "webp", "gif"}
ALLOWED_AUDIO_EXTENSIONS = {"webm", "mp3", "wav", "ogg", "m4a", "mp4"}

UPLOAD_DIR.mkdir(exist_ok=True)
GENERATED_AUDIO_DIR.mkdir(parents=True, exist_ok=True)

app = Flask(__name__, static_folder="static", template_folder="templates")
app.config["MAX_CONTENT_LENGTH"] = 12 * 1024 * 1024


def allowed_image(filename):
	return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_IMAGE_EXTENSIONS


def allowed_audio(filename):
	return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_AUDIO_EXTENSIONS


@app.get("/")
def index():
	return render_template("index.html")


@app.post("/api/consult")
def consult():
	patient_text = request.form.get("patient_text", "").strip()
	image_file = request.files.get("image")
	audio_file = request.files.get("audio")
	audio_transcript = ""

	if audio_file is not None and audio_file.filename:
		if not allowed_audio(audio_file.filename):
			return jsonify(error="Please upload a supported audio file or record again."), 400

		audio_name = f"{uuid.uuid4().hex}_{secure_filename(audio_file.filename)}"
		audio_path = UPLOAD_DIR / audio_name
		audio_file.save(audio_path)
		try:
			audio_transcript = convert_audio_to_text(str(audio_path)).strip()
		finally:
			audio_path.unlink(missing_ok=True)

	if audio_transcript:
		if patient_text:
			patient_text = f"{patient_text}\n\nTranscribed speech: {audio_transcript}"
		else:
			patient_text = audio_transcript

	if not patient_text:
		return jsonify(error="Please describe the symptoms or record your voice before submitting."), 400

	if image_file is None or image_file.filename == "":
		return jsonify(error="Please upload a skin image."), 400

	if not allowed_image(image_file.filename):
		return jsonify(error="Please upload a PNG, JPG, JPEG, WEBP, or GIF image."), 400

	upload_name = f"{uuid.uuid4().hex}_{secure_filename(image_file.filename)}"
	upload_path = UPLOAD_DIR / upload_name
	image_file.save(upload_path)

	try:
		doctor_response = brain_of_doctor(patient_text, image_filepath=str(upload_path))

		audio_url = None
		audio_error = None
		try:
			audio_path = GENERATED_AUDIO_DIR / f"{uuid.uuid4().hex}.mp3"
			convert_text_to_audio(doctor_response, audio_output_path=audio_path)
			audio_url = f"/generated/{audio_path.name}"
		except Exception as exc:
			audio_error = str(exc)

		return jsonify(
			response=doctor_response,
			audio_url=audio_url,
			audio_error=audio_error,
			transcript=audio_transcript,
		)
	except Exception as exc:
		return jsonify(error=str(exc)), 500
	finally:
		upload_path.unlink(missing_ok=True)


@app.get("/generated/<path:filename>")
def generated_audio(filename):
	return send_from_directory(GENERATED_AUDIO_DIR, filename, mimetype="audio/mpeg")


if __name__ == "__main__":
	app.run(debug=True)
