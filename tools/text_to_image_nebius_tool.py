from dotenv import load_dotenv
load_dotenv()
import requests
from PIL import Image

import os
from openai import OpenAI

client = OpenAI(
    base_url="https://api.studio.nebius.com/v1/",
    api_key=os.environ.get("NEBIUS_API_KEY")
)

response = client.images.generate(
    model="black-forest-labs/flux-schnell",
    response_format="url",
    extra_body={
        "response_extension": "png",
        "width": 1024,
        "height": 1024,
        "num_inference_steps": 4,
        "negative_prompt": "",
        "seed": -1,
        "loras": None
    },
    prompt="Panda playing game in a laptop"
)

# Convert response to dict
resp_dict = response.to_dict()
print(resp_dict)  # Debug - check the response structure

# Extract image URL
image_url = resp_dict["data"][0]["url"]

# Download and save
img_data = requests.get(image_url).content
with open("generated_image.png", "wb") as f:
    f.write(img_data)

image = Image.open("generated_image.png")
image.show()

print("✅ Image saved as generated_image.png")
