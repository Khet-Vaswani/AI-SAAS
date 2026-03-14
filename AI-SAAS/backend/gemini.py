import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

model = genai.GenerativeModel("gemini-2.0-flash")

PROMPTS = {
    "blog": "Write a detailed, SEO-optimized blog post about: {topic}. Include introduction, main points, and conclusion.",
    "email": "Write a professional email about: {topic}. Make it clear, concise and compelling.",
    "caption": "Write 5 engaging social media captions about: {topic}. Include relevant hashtags.",
    "ad": "Write a compelling advertisement copy for: {topic}. Focus on benefits and call to action.",
    "product": "Write a detailed product description for: {topic}. Highlight features and benefits."
}

def generate_content(gen_type: str, topic: str) -> str:
    try:
        if gen_type not in PROMPTS:
            return "Invalid generation type"

        prompt = PROMPTS[gen_type].format(topic=topic)
        response = model.generate_content(prompt)
        return response.text

    except Exception as e:
        print(f"Gemini error: {str(e)}")
        return "Error generating content. Please try again."