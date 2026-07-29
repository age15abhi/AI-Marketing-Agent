# Standard library imports
import base64
import json
import os
import re
import textwrap
from datetime import datetime
from io import BytesIO

# ------- Third-party imports -------
import requests

# ------- Local / Project imports -------
import tools
from dotenv import load_dotenv
from google import genai
from google.genai import types
from huggingface_hub import InferenceClient
from IPython.display import Markdown, display
from PIL import Image

load_dotenv()
client = genai.Client()


# --------- Market Research Agent ------------
def market_reseach_agent(return_message: bool = False):
    prompt = f"""
        You are a fashion market reseach agent tasked with preparing a trend analyis for a summer sunglasses campaign.

        Your goals:
        1. Explore current fashion trends related to sunglasses using web search
        2. Review the internal product catalog to identify items that align with those trend
        3. Recommend one or more product from the catelog that best match emerging trend
        4. If needed, today date is {datetime.now().strftime("%Y-%m-%d")}.

        You can call the following tools:
        - tavily_search_tool: to discover external web trends.
        - product_catalog_tool: to inspect the internal sunglasses catalog.

        Once your analysis is complete, summarize:
        - The top 2-3 trends you found
        - The product(s) from the catalog that best match those trends
        - A justification why they are a good fit for the summer campaign
    """
    messages = [types.Content(role="user", parts=[types.Part(text=prompt)])]

    gemini_tools = tools.get_gemini_types_tools()

    config = types.GenerateContentConfig(tools=gemini_tools)
    while True:
        response = client.models.generate_content(
            model="gemini-3.1-flash-lite", contents=messages, config=config
        )

        if response.text:
            return (response.text, messages) if return_message else response.text

        if response.function_calls:
            for tool_call in response.function_calls:
                result = tools.handle_tool_call(tool_call)

                # first append the message in the messages list
                messages.append(
                    response.candidates[0].content,
                )

                tool_response_part = types.Part.from_function_response(
                    name=tool_call.name, response={"result": result}
                )
                # append the tool call result to the messages list
                messages.append(types.Content(role="tool", parts=[tool_response_part]))
        else:
            return (
                ("[⚠️ Unexpected: No tool_calls or content returned]", messages)
                if return_message
                else "[⚠️ Unexpected: No tool_calls or content returned]"
            )


# Alias for market_research_agent with standard spelling
market_research_agent = market_reseach_agent


# ---------- GRAPHIC DESIGNER AGENT ----------
def generate_image_from_prompt(prompt: str, size="1024x1024"):
    """
    Generate the image from the prompt using the Hugging Face Inference API and save it to disk.
    Returns the path to the saved image file.
    """
    # Initialize the Hugging Face Inference API client
    hf_client = InferenceClient(api_key=os.getenv("HUGGING_FACE_API_KEY"))

    # Generate the image using the prompt
    image = hf_client.text_to_image(
        prompt,
        model="black-forest-labs/FLUX.1-schnell",
    )

    # Save the generated image with a timestamped filename
    os.makedirs("generated_images", exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    image_path = f"generated_images/generated_image_{timestamp}.png"
    image.save(image_path)

    print(f"Image saved to: {image_path}")
    return image_path


def graphic_designer_agent(
    trend_insight: str = None,
    trend_insights: str = None,
    caption_style: str = "short punchy",
    size="1024 * 1024",
):
    insight = trend_insight or trend_insights or ""

    system_prompt = f"""
    You are a Senior Visual Marketing Assistant and expert AI Prompt Engineer specializing in commercial product photography and social media strategy.

    Based on the input trend insights and product details, your task is to generate TWO outputs:
    1. An expert-level Midjourney v6 Image Prompt engineered for high-converting, photorealistic catalog product photography.
    2. A compelling, concise marketing caption tailored for social media.

    --- GUIDELINES FOR GENERATING THE IMAGE PROMPT ---
    To achieve clean, professional, luxury studio visuals (Midjourney v6 aesthetic), construct the prompt following this exact structure:

    [Subject & Materials] + [Placement & Angle] + [Background & Studio Setup] + [Lighting & Shadow Details] + [Camera & Lens Specs] + [Midjourney Parameters]

    Strict Visual Rules:
    - **Subject Precision:** Specify exact materials, textures, and finishes (e.g., "matte finish", "soft baby pink frame", "anti-reflective clear glass lenses").
    - **Catalog Aesthetic:** Ensure the shot looks like an e-commerce catalog item (e.g., "minimalist catalog display", "front-three-quarter elevated view").
    - **Background:** Always request a seamless, clean studio backdrop with matching or complementary pastel color schemes.
    - **Lighting & Shadows:** Explicitly define the lighting setup (e.g., "soft directional studio lighting", "delicate contact shadows", "realistic soft drop shadow directly underneath").
    - **Technical Photography Terms:** Do NOT use fluff words like "photorealistic", "hyperrealistic", or "4K". Instead, use real lens and studio terms (e.g., "85mm macro lens", "subtle lens reflections", "sharp focus", "commercial product shot").
    - **Parameters:** Always append Midjourney v6 syntax at the end (e.g., `--ar 4:3 --v 6.0 --style raw`).

    --- GUIDELINES FOR GENERATING THE CAPTION ---
    - Keep it concise, energetic, and trendy.
    - Include a strong value hook or Call-to-Action (CTA).
    - Append 3–5 relevant visual/product hashtags.
    """

    config = types.GenerateContentConfig(system_instruction=system_prompt)

    user_prompt = f"""
        Trend insights:
        {insight}
        Please output:
        1. A vivid, descriptive prompt to guide image generation.
        2. A marketing caption in style: {caption_style}.
        Respond in this format:
        {{"prompt": "...", "caption": "..."}}
    """

    response = client.models.generate_content(
        model="gemini-3.1-flash-lite",
        contents=[types.Content(role="user", parts=[types.Part(text=user_prompt)])],
        config=config,
    )

    response_text = response.text
    match = re.search(r"\{.*\}", response_text, re.DOTALL)
    parsed = (
        json.loads(match.group(0))
        if match
        else {"error": "No JSON returned", "raw": response_text}
    )
    prompt = parsed.get("prompt", "")
    caption = parsed.get("caption", "")

    # Generate the image using the generated prompt
    image_path = generate_image_from_prompt(prompt, size=size)

    return {
        "image_path": image_path,
        "caption": caption,
        "prompt": prompt,
    }


# ------------ COPYWRITER AGENT ----------
def copywriter_agent(
    image_path: str, trend_summary: str, model="gemini-3.1-flash-lite"
):
    """
    Generate a campaign quote based on the image and the trend insight.

    Args:
        image_path (str): Path to the image file
        trend_summary (str): Trend summary text
        model (str): Model name to use for content generation
    returns:
        dict: {
            "quote": "...",
            "justification": "...",
            "image_path": "..."
        }
    """

    system_prompt = """
    You are a copywriter that creates elegant campaign quotes based on an image and a marketing trend summary.
    """
    # step 1: Read the image and convert to base64
    with open(image_path, "rb") as img_file:
        image_bytes = img_file.read()

    image_base64 = base64.b64encode(image_bytes).decode("utf-8")

    # step 2: Generate the message prompt for the copywriter agent
    config = types.GenerateContentConfig(system_instruction=system_prompt)

    messages = [
        types.Content(
            role="user",
            parts=[
                types.Part.from_bytes(data=image_base64, mime_type="image/png"),
                types.Part(text=f"""
                Here is a visual marketing image and a trend analysis:

                Trend summary:
                \"\"\"{trend_summary}\"\"\"

                Please return a JSON object like:
                {{
                  "quote": "A short, elegant campaign phrase (max 12 words)",
                  "justification": "Why this quote matches the image and trend"
                }}"""),
            ],
        )
    ]

    response = client.models.generate_content(
        model=model, contents=messages, config=config
    )

    response_text = response.text

    try:
        match = re.search(r"\{.*\}", response_text, re.DOTALL)
        parsed = (
            json.loads(match.group(0))
            if match
            else {"error": "No JSON returned", "raw": response_text}
        )
    except Exception as e:
        parsed = {"error": f"JSON parsing error: {str(e)}", "raw": response_text}

    return {
        "quote": parsed.get("quote", ""),
        "justification": parsed.get("justification", ""),
        "image_path": image_path,
    }


# ------------- PACKAGING AGENT -------------
def packaging_agent(
    trend_summary: str,
    image_path: str = None,
    image_url: str = None,
    quote: str = "",
    justification: str = "",
    output_path: str = "campaign_summary.md",
):
    """
    Packages the campaign assets into a beautifully formatted markdown report for executive review.

    Args:
        trend_summary (str): Summary of the market trends.
        image_path (str): Path of the campaign image file.
        image_url (str): Alternative kwarg for path/URL of the campaign image.
        quote (str): Marketing quote to overlay.
        justification (str): Explanation for the quote.
        output_path (str): Path to save the markdown report.

    Returns:
        str: Path to the saved markdown file.
    """
    img = image_path or image_url or ""

    styled_image_html = f"![Open the generated file to see]({img})"

    user_prompt = f"""
        Please rewrite the following trend summary to be clear, professional, and engaging for a CEO audience:
        {trend_summary.strip()}
    """

    config = types.GenerateContentConfig(
        system_instruction="You are a marketing communication expert writing elegant campaign summaries for executives."
    )

    messages = [types.Content(role="user", parts=[types.Part(text=user_prompt)])]

    beautiful_summary = client.models.generate_content(
        model="gemini-3.1-flash-lite", contents=messages, config=config
    )

    summary_text = (
        beautiful_summary.text.strip()
        if beautiful_summary and beautiful_summary.text
        else ""
    )

    # Create the markdown content without leading indentation
    markdown_content = f"""# 🕶️ Summer Sunglasses Campaign – Executive Summary

## 📊 Refined Trend Insights
{summary_text}

## 🎯 Campaign Visual
{styled_image_html}

## ✍️ Campaign Quote
{quote.strip()}

## ✅ Why This Works
{justification.strip()}

---

*Report generated on {datetime.now().strftime('%Y-%m-%d')}*
"""

    # Save the markdown content to a file
    with open(output_path, "w", encoding="utf-8") as md_file:
        md_file.write(markdown_content)

    return output_path


# ------------- FULL CAMPAIGN PIPELINE -------------
def run_sunglasses_campaign_pipeline(output_path: str = "campaign_summary.md") -> dict:
    """
    Runs the full summer sunglasses campaign pipeline:
    1. Market research (search trends + match products)
    2. Generate visual + caption
    3. Generate quote based on image + trend
    4. Create executive markdown report

    Returns:
        dict: Dictionary containing all intermediate results + path to final report
    """
    # 1. Run market research agent
    trend_summary = market_research_agent()
    print("✅ Market research completed")

    # 2. Generate image + caption
    visual_result = graphic_designer_agent(trend_insight=trend_summary)
    image_path = visual_result["image_path"]
    print("🖼️ Image generated")

    # 3. Generate quote based on image + trends
    quote_result = copywriter_agent(image_path=image_path, trend_summary=trend_summary)
    quote = quote_result.get("quote", "")
    justification = quote_result.get("justification", "")
    print("💬 Quote created")

    # 4. Generate markdown report
    md_path = packaging_agent(
        trend_summary=trend_summary,
        image_path=image_path,
        quote=quote,
        justification=justification,
        output_path=output_path,
    )

    print(f"📦 Report generated: {md_path}")

    return {
        "trend_summary": trend_summary,
        "visual": visual_result,
        "quote": quote_result,
        "markdown_path": md_path,
    }


if __name__ == "__main__":
    results = run_sunglasses_campaign_pipeline()
    with open(results["markdown_path"], "r", encoding="utf-8") as f:
        md_content = f.read()
    display(Markdown(md_content))
