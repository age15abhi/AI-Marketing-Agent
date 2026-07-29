# 🕶️ AI Marketing Agent - Summer Sunglasses Campaign

An end-to-end, multi-agent AI system designed to automate luxury marketing campaigns. The pipeline combines external market trend search, internal inventory auditing, AI prompt engineering, photorealistic image generation, multimodal copywriting, and executive Markdown report packaging.

---

## 📐 High-Level Architecture Flow

![High Level Architecture Flowchart - Excalidraw Style](architecture_diagram.jpg)

### Mermaid Flowchart Diagram

```mermaid
flowchart TD
    Start([User / Pipeline Trigger]) --> Step1[1. Market Research Agent]
    
    subgraph Market Research
        Step1 -->|Web Search| Tavily[Tavily Search API]
        Step1 -->|Catalog Search| Catalog[Product Catalog Database]
        Tavily -->|Market Trends| Step1
        Catalog -->|SKU Specifications| Step1
    end
    
    Step1 -->|Trend Insights + Matched SKUs| Step2[2. Graphic Designer Agent]
    
    subgraph Visual Generation
        Step2 -->|Prompt Engineering| PromptEng[Midjourney v6 / FLUX Prompt]
        PromptEng -->|Hugging Face API| Flux[FLUX.1-schnell Model]
        Flux -->|Saved Image| ImageFile[generated_images/*.png]
    end
    
    Step2 -->|Image Path + Caption| Step3[3. Copywriter Agent]
    
    subgraph Multimodal Copywriting
        ImageFile -->|Base64 Multimodal Input| Step3
        Step3 -->|Gemini Vision Analysis| Quote[Campaign Quote & Justification]
    end
    
    Step3 -->|Quote + Justification| Step4[4. Packaging Agent]
    
    subgraph Executive Report Packaging
        Step4 -->|LLM Synthesis| ExecSummary[CEO Trend Summary & Formatting]
        ExecSummary -->|Write Markdown| Report[campaign_summary.md]
    end
    
    Step4 --> End([Pipeline Output: Final Markdown Report + Assets])
```

### Excalidraw Style Flowchart (ASCII)

```text
 +----------------------------------------------------------------------------------+
 |                       run_sunglasses_campaign_pipeline()                          |
 +----------------------------------------------------------------------------------+
                                          |
                                          v
 +----------------------------------------------------------------------------------+
 |  1. Market Research Agent                                                        |
 |  - Tavily Search API ---> Discovers fashion trends (e.g. Sport Wraparound)      |
 |  - Product Catalog Tool -> Matches internal SKUs (SG001, SG003, SG004)           |
 +----------------------------------------------------------------------------------+
                                          |
                                  (Trend Summary)
                                          v
 +----------------------------------------------------------------------------------+
 |  2. Graphic Designer Agent                                                       |
 |  - Prompt Engineering -> Midjourney v6 / FLUX.1 structured prompt                |
 |  - Hugging Face Client -> FLUX.1-schnell text-to-image generation                 |
 |  - Saves visual to    -> generated_images/generated_image_YYYYMMDD_HHMMSS.png    |
 +----------------------------------------------------------------------------------+
                                          |
                           (Image Path + Caption & Prompt)
                                          v
 +----------------------------------------------------------------------------------+
 |  3. Copywriter Agent                                                             |
 |  - Base64 Encoding   -> Reads generated image                                    |
 |  - Gemini Vision AI  -> Evaluates visual + trend summary                         |
 |  - Generates Output  -> Short campaign quote & strategic justification           |
 +----------------------------------------------------------------------------------+
                                          |
                        (Quote + Justification + Image Path)
                                          v
 +----------------------------------------------------------------------------------+
 |  4. Packaging Agent                                                              |
 |  - Executive LLM    -> Rewrites trend insights for CEO level                     |
 |  - Markdown Builder -> Combines visual, quote, justification & metadata          |
 |  - Output File      -> campaign_summary.md                                       |
 +----------------------------------------------------------------------------------+
```

---

## 🌳 Project Tree Structure

```text
marketing_agent/
├── agent.py                 # Core multi-agent pipeline and definitions
├── tools.py                 # Tavily search & Product Catalog tool definitions
├── inventory_utils.py       # Catalog data loader and pandas dataframe helper
├── architecture_diagram.jpg # High-level architecture Excalidraw design diagram
├── campaign_summary.md      # Generated executive Markdown report
├── generated_images/        # Output directory for generated campaign visuals
│   └── generated_image_*.png
├── requirement.txt          # Python project dependencies
├── .env                     # Environment variables (API Keys)
├── .gitignore               # Git ignore rules
└── README.md                # Project documentation
```

---

## ⚙️ Setup & Installation Guide

### Prerequisites
- Python 3.10 or higher
- API Keys for:
  - **Google Gemini API** (`GEMINI_API_KEY`)
  - **Hugging Face Inference API** (`HUGGING_FACE_API_KEY`)
  - **Tavily Search API** (`TAVILY_API_KEY`)

### Step-by-Step Setup

1. **Clone the Repository**
   ```bash
   git clone <repository_url>
   cd marketing_agent
   ```

2. **Create and Activate Virtual Environment**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirement.txt
   ```

4. **Configure Environment Variables**
   Create a `.env` file in the root directory:
   ```env
   GEMINI_API_KEY=your_google_gemini_api_key
   HUGGING_FACE_API_KEY=your_hugging_face_api_key
   TAVILY_API_KEY=your_tavily_api_key
   ```

5. **Run the Campaign Pipeline**
   ```bash
   python agent.py
   ```

---

## 🤖 Step-by-Step Agent Outputs

### 1. `market_research_agent()`
- **Input:** None (queries external web & internal catalog automatically).
- **Return Type:** `str` (or `tuple(str, list)` if `return_message=True`).
- **Return Example:**
  ```text
  "The top 2-3 trends found for Summer 2026 are:
   1. Aerodynamic Wraparound / Sporty Shields
   2. Modernized Retro & Bold Frames (Cat-Eye / Wayfarer)
   Product Recommendations:
   - Sport (SG004): Matches active fashion & performance aesthetics.
   - Mystique (SG003): Captures vintage glamour with sharp lines."
  ```

### 2. `graphic_designer_agent(trend_insight)`
- **Input:** `trend_insight` (string from research agent).
- **Return Type:** `dict`
- **Return Structure & Example:**
  ```json
  {
    "image_path": "generated_images/generated_image_20260729_124951.png",
    "caption": "Velocity in every detail. Step into the future of sport. #Summer2026 #EyewearTrends",
    "prompt": "A professional product photography trio showcasing Summer 2026 sunglasses... --ar 4:5 --v 6.0 --style raw"
  }
  ```

### 3. `copywriter_agent(image_path, trend_summary)`
- **Input:** `image_path` (string), `trend_summary` (string).
- **Return Type:** `dict`
- **Return Structure & Example:**
  ```json
  {
    "quote": "Velocity in every detail. Step into the future of style.",
    "justification": "The quote emphasizes speed and futurism, directly aligning with the sporty shield visual aesthetic.",
    "image_path": "generated_images/generated_image_20260729_124951.png"
  }
  ```

### 4. `packaging_agent(trend_summary, image_path, quote, justification, output_path)`
- **Input:** `trend_summary`, `image_path`, `quote`, `justification`, `output_path`.
- **Return Type:** `str` (File path of saved markdown report).
- **Return Example:** `"campaign_summary.md"`

### 5. `run_sunglasses_campaign_pipeline(output_path)`
- **Input:** `output_path` (optional string, defaults to `"campaign_summary.md"`).
- **Return Type:** `dict`
- **Return Structure & Example:**
  ```json
  {
    "trend_summary": "...",
    "visual": {
      "image_path": "generated_images/generated_image_20260729_124951.png",
      "caption": "...",
      "prompt": "..."
    },
    "quote": {
      "quote": "...",
      "justification": "...",
      "image_path": "..."
    },
    "markdown_path": "campaign_summary.md"
  }
  ```
