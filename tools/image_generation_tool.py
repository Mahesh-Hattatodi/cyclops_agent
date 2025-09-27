import os
from huggingface_hub import InferenceClient
from dotenv import load_dotenv
from PIL import Image

# Load environment variables from .env
load_dotenv()
api_key = os.getenv("HF_API_KEY")

# Initialize Hugging Face inference client
client = InferenceClient(
    provider="hf-inference",
    api_key=api_key,
)

# Generate image
prompt = "Astronaut riding a horse"
image = client.text_to_image(prompt, model="black-forest-labs/FLUX.1-dev")

# Save image
image_path = "astronaut_horse.png"
image.save(image_path)
print(f"Image saved at {image_path}")

# Display image
image.show()
