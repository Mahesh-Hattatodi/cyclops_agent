import os
from huggingface_hub import InferenceClient
from IPython.display import Video
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()
api_key = os.getenv("HF_API_KEY")

# Make sure HF_TOKEN is set in your environment
client = InferenceClient(
    provider="replicate",
    api_key=api_key,
)

# Generate video
video_bytes = client.text_to_video(
    "A young man walking on the street",
    model="Wan-AI/Wan2.2-T2V-A14B",
)

# Save raw bytes to a file
video_path = "generated_video.mp4"
with open(video_path, "wb") as f:
    f.write(video_bytes)

print(f"Video saved to {video_path}")

os.startfile("generated_video.mp4")  # Windows
