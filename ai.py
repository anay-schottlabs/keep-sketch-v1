import torch
from diffusers import AutoPipelineForImage2Image
from diffusers.utils import load_image
from transformers import pipeline
from time import perf_counter

def process_image_with_ai(filename: str, prompt: str, negative_prompt: str) -> None:
    pipe = AutoPipelineForImage2Image.from_pretrained(
        "stable-diffusion-v1-5/stable-diffusion-v1-5",
        torch_dtype=torch.float16,
        variant="fp16",
        use_safetensors=True
    )

    if torch.cuda.is_available():
        print("---------------------------------------")
        print(f"Using CUDA {torch.version.cuda}")
        print("---------------------------------------")
        pipe.to("cuda")
    else:
        print("---------------------------------------")
        print("CUDA unavailable, using CPU instead")
        print("---------------------------------------")
        pipe.to("cpu")

    start = perf_counter()

    # prepare image
    init_image = load_image(filename)

    # pass prompt and image to pipe
    image = pipe(
        prompt=prompt,
        negative_prompt=negative_prompt,
        image=init_image
    ).images[0]

    # export image
    image.save(filename)

    end = perf_counter()
    print("---------------------------------------")
    print(f"Total time: {round(end - start)} seconds")
    print("---------------------------------------")

def generate_fortune(filename: str, prompt: str) -> None:
    pipe = pipeline("image-text-to-text", model="llava-hf/llava-interleave-qwen-0.5b-hf")

    start = perf_counter()

    messages = [
        {
            "role": "user",
            "content": [
                {
                    "type": "image",
                    "image": filename,
                },
                {"type": "text", "text": prompt},
            ],
        }
    ]

    outputs = pipe(
        text=messages,
        max_new_tokens=60,
        return_full_text=False # don't include prompt in result
    )

    end = perf_counter()
    print("---------------------------------------")
    print(f"Total time: {round(end - start)} seconds")
    print("---------------------------------------")
    
    return outputs[0]["generated_text"]

# prompt stuff
image_prompt = lambda race, gender: (
    f"Sketch-style portrait of a {race} {gender} with strong black outlines, minimal or no color. "
    f"Include the original person, but replace the background with a vibrant gradient. "
    f"Focus on bold outer lines, no photorealism or shading."
)
image_negative_prompt = (
    f"text, letters, colored fills, photorealism, photographic backgrounds, "
    f"blurry outlines, messy lines, extra objects, distorted features, clutter, "
)
fortune_prompt = (
    "Write a short, two sentence rhyming fortune for the person in this image."
    "Predict something that will happen to the person."
    "The fortune/prediction should span two separate unique sentences."
)
