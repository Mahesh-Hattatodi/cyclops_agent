import os
import requests
from huggingface_hub import InferenceClient
from langchain_core.tools import tool
from openai import OpenAI


@tool
def generate_image(prompt: str) -> str:
    """Helper tool to generate images. Can answer other questions normally."""
    client = OpenAI(
        base_url="https://api.studio.nebius.com/v1/",
        api_key=os.environ.get("NEBIUS_API_KEY")
    )

    response = client.images.generate(
        model="black-forest-labs/flux-schnell",
        response_format="url",
        extra_body={
            "response_extension": "png",
            "width": 512,
            "height": 512,
            "num_inference_steps": 4,
            "negative_prompt": "",
            "seed": -1,
            "loras": None
        },
        prompt=prompt
    )

    resp_dict = response.to_dict()
    print(resp_dict)

    image_url = resp_dict["data"][0]["url"]

    save_path = f"{prompt.replace(' ', '_')}.png"

    img_data = requests.get(image_url).content
    with open(save_path, "wb") as f:
        f.write(img_data)

    return f"Image generated and saved at {save_path}"


@tool
def generate_video(prompt: str) -> str:
    """Helper tool to generate video. Can answer other questions normally."""
    api_key = os.getenv("HF_API_KEY")
    client = InferenceClient(provider="replicate", api_key=api_key)

    video_bytes = client.text_to_video(
        prompt,
        model="Wan-AI/Wan2.2-T2V-A14B",
    )

    save_path = f"{prompt.replace(' ', '_')}.mp4"

    with open(save_path, "wb") as f:
        f.write(video_bytes)

    return f"Video generated and saved at {save_path}"
