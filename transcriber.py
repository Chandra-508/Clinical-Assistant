
from faster_whisper import WhisperModel

# Load Whisper model
model = WhisperModel(
    "medium",
    device="cpu",
    compute_type="int8"
)


def transcribe(file_path):

    segments, info = model.transcribe(
        file_path,
        beam_size=5
    )

    transcript = ""

    for segment in segments:
        transcript += segment.text + " "

    return transcript.strip()
