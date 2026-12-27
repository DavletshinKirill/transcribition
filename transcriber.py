import os
import shutil
import whisper


class Transcriber:
    def __init__(self, model_name: str = "base"):
        self.model = whisper.load_model(model_name)

        if shutil.which("ffmpeg") is None:
            raise FileNotFoundError("FFmpeg not found in PATH")

    def transcribe(self, video_path: str) -> str:
        video_path = os.path.abspath(video_path)

        if not os.path.isfile(video_path):
            raise FileNotFoundError(f"Video file not found: {video_path}")

        result = self.model.transcribe(video_path, fp16=False)
        return result["text"].strip()
