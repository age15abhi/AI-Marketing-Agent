import json
import os

import pandas as pd
import requests
from dotenv import load_dotenv
from google.genai import types
from inventory_utils import create_inventory_dataframe
from tavily import TavilyClient

# Session setup (optional)
session = requests.Session()
session.headers.update(
    {"User-Agent": "LF-ADP-Agent/1.0 (mailto:your.email@example.com)"}
)

load_dotenv()

# TOOL IMPLEMENTATIONS


def tavily_search_tool(
    query: str, max_results: int = 5, include_images: bool = False
) -> list[dict[str, str]]:
    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        raise ValueError("TAVILY_API_KEY not found in environment variables.")

    client = TavilyClient(api_key=api_key)

    retries = 3
    last_error = None

    for attempt in range(retries):
        try:
            response = client.search(
                query=query, max_results=max_results, include_images=include_images
            )
            results = []

            for item in response.get("results", []):
                results.append(
                    {
                        "title": item.get("title", ""),
                        "content": item.get("content", ""),
                        "utl": item.get("url", ""),
                    }
                )

            if include_images:
                for img_url in response.get("images_urls", []):
                    results.append({"image_url": img_url})

            return results
        except Exception as e:
            last_error = e
            if attempt < max_retries - 1:
                time.sleep(1.5 * (attempt + 1))  # backoff: 1.5s, 3s
                continue
    return [{"error": str(last_error)}]


def product_catalog_tool(max_items: int = 10) -> list[dict[str, str]]:
    inventory_df = create_inventory_dataframe()
    return inventory_df.head(max_items).to_dict(orient="records")


# Tool metadata from llms


def get_available_tools():
    return [
        {
            "type": "function",
            "function": {
                "name": "tavily_search_tool",
                "description": "Search for information using the Tavily API. Returns a list of results",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "The search query string",
                        },
                        "max_results": {
                            "type": "integer",
                            "description": "Maximum number of results to return",
                        },
                        "include_images": {
                            "type": "boolean",
                            "description": "Whether to include image URLs in the results",
                        },
                    },
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "product_catalog_tool",
                "description": "Retrieve a list of products from the inventory database. Returns a list of product records",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "max_items": {
                            "type": "integer",
                            "description": "Maximum number of product records to return",
                        }
                    },
                },
            },
        },
    ]


def get_gemini_types_tools():
    return [
        types.Tool(
            function_declarations=[
                # 1. Tavily Search Tool
                types.FunctionDeclaration(
                    name="tavily_search_tool",
                    description="Search for information using the Tavily API. Returns a list of results",
                    parameters=types.Schema(
                        type="OBJECT",
                        properties={
                            "query": types.Schema(
                                type="STRING",
                                description="The search query string",
                            ),
                            "max_results": types.Schema(
                                type="INTEGER",
                                description="Maximum number of results to return",
                            ),
                            "include_images": types.Schema(
                                type="BOOLEAN",
                                description="Whether to include image URLs in the results",
                            ),
                        },
                        # Optional: Explicitly require the search query
                        required=["query"],
                    ),
                ),
                # 2. Product Catalog Tool
                types.FunctionDeclaration(
                    name="product_catalog_tool",
                    description="Retrieve a list of products from the inventory database. Returns a list of product records",
                    parameters=types.Schema(
                        type="OBJECT",
                        properties={
                            "max_items": types.Schema(
                                type="INTEGER",
                                description="Maximum number of product records to return",
                            )
                        },
                    ),
                ),
            ]
        )
    ]


def handle_tool_call(tool_call: types.FunctionCall) -> str:
    tool_name = tool_call.name
    tool_args = tool_call.args

    tools_map = {
        "tavily_search_tool": tavily_search_tool,
        "product_catalog_tool": product_catalog_tool,
    }

    return tools_map[tool_name](**tool_args)
