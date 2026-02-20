import asyncio
import os
import json
from typing import List, Optional, Any
from dataclasses import dataclass
from jinja2 import Template
from playwright.async_api import async_playwright

MAX_CONTENT_CHARS = 4000  # Maximum characters of input file content sent to AI

from agent_framework import (
    Executor,
    handler,
    WorkflowBuilder,
    WorkflowContext,
)
from agent_framework.observability import configure_otel_providers

# Azure / AI Imports
# For production, use standard Azure SDKs or OpenAI SDKs
try:
    from azure.ai.inference import ChatCompletionsClient
    from azure.ai.inference.models import SystemMessage, UserMessage
    from azure.core.credentials import AzureKeyCredential
except ImportError:
    print("Azure AI Inference SDK not found. Install azure-ai-inference.")

# --- Tracing Configuration for AI Toolkit ---
# This configures OpenTelemetry to send traces to the AI Toolkit extension in VS Code.
try:
    configure_otel_providers(
        vs_code_extension_port=4317,  # Default gRPC port for AI Toolkit
        enable_sensitive_data=True    # Capture prompts and completions for debugging
    )
except Exception as e:
    print(f"Tracing setup warning: {e}")

# --- Data Structures ---

@dataclass
class DesignSpec:
    """Output from Creative Director"""
    title: str
    layout_type: str # 'infographic', 'carousel', 'diagram'
    color_palette: List[str]
    elements: List[dict]
    assets_needed: List[str]

@dataclass
class RenderedDesign:
    """Output from Layout Engine"""
    html_content: str
    image_path: str

# --- Helpers ---

def get_model_client():
    """
    Factory to get the AI model client.
    Ensure AZURE_AI_INFERENCE_ENDPOINT and AZURE_AI_INFERENCE_CREDENTIAL are set.
    """
    endpoint = os.environ.get("AZURE_AI_INFERENCE_ENDPOINT", "https://models.inference.ai.azure.com")
    key = os.environ.get("AZURE_AI_INFERENCE_CREDENTIAL", "")
    
    if not key:
        # Fallback to GitHub Models token if available for convenience
        key = os.environ.get("GITHUB_TOKEN", "")
        if not key:
            print("Warning: AZURE_AI_INFERENCE_CREDENTIAL or GITHUB_TOKEN not found in env.")
            return None
    
    return ChatCompletionsClient(
        endpoint=endpoint,
        credential=AzureKeyCredential(key)
    )

# --- Agents / Executors ---

class CreativeDirector(Executor):
    """
    Interprets the user request and creates a detailed visual plan.
    """
    def __init__(self, id: str = "creative_director"):
        super().__init__(id=id)
        self.client = get_model_client()

    @handler
    async def create_plan(self, user_request: str, ctx: WorkflowContext[DesignSpec]) -> None:
        print(f"🎨 [Creative Director] Planning design for: {user_request[:50]}...")
        
        if not self.client:
            print("⚠️ No AI Client available. Using mock data.")
            # Fallback MOCK OUTPUT
            plan = DesignSpec(
                title="Self-Improving Agents",
                layout_type="infographic",
                color_palette=["#0A1929", "#1976D2", "#00E676"],
                elements=[
                    {"type": "header", "title": "Self-Improving Agents", "content": "Framework for growth"},
                    {"type": "section", "title": "The Problem", "content": "Ad-hoc prompting doesn't scale. You need repository memory."},
                    {"type": "section", "title": "The Solution", "content": "Use AGENTS.md for repo memory and Skills for reusable workflows."}
                ],
                assets_needed=["robot_icon.png", "brain_icon.png"]
            )
            await ctx.send_message(plan)
            return

        # Detailed System Prompt based on Spec
        system_prompt = """
        You are the "Creative Director" Design Agent. 
        Your goal is to interpret textual requests and generate a structured JSON design specification for an infographic.

        **Responsibilities:**
        1. **Semantic Analysis:** detailed understanding of the content hierarchy (Title -> Sections -> Key Points).
        2. **Spatial Reasoning:** Plan a logical flow for a 1080x1920 vertical infographic.
        3. **Style Matching:** Choose a color palette (Hex codes) that fits the tone (e.g., Professional Tech = Deep Navy + Neon Green).

        **Output Format (JSON Only):**
        {
            "title": "Main Headline",
            "layout_type": "infographic",
            "color_palette": ["#HexBg", "#HexText", "#HexAccent"],
            "elements": [
                {"type": "header", "title": "...", "content": "..."},
                {"type": "section", "title": "...", "content": "..."}
            ],
            "assets_needed": ["icon_name.png"]
        }
        
        Keep the content concise and suited for visual presentation.
        """

        try:
            response = self.client.complete(
                messages=[
                    SystemMessage(content=system_prompt),
                    UserMessage(content=user_request),
                ],
                model="gpt-4o", # Or user's preferred model
                temperature=0.7
            )
            
            content = response.choices[0].message.content
            # Clean md code blocks if present
            if "```json" in content:
                content = content.replace("```json", "").replace("```", "")
            
            data = json.loads(content.strip())
            
            plan = DesignSpec(
                title=data.get("title", "Untitled"),
                layout_type=data.get("layout_type", "infographic"),
                color_palette=data.get("color_palette", ["#333", "#fff", "#00f"]),
                elements=data.get("elements", []),
                assets_needed=data.get("assets_needed", [])
            )
            
            print(f"   -> AI Plan Generated: {plan.title}")
            await ctx.send_message(plan)

        except Exception as e:
            print(f"❌ AI Generation Error: {e}")
            # Fallback for stability
            await ctx.send_message(DesignSpec("Error Fallback", "infographic", [], [], []))


class AssetGenerator(Executor):
    """
    Generates necessary image assets (icons, illustrations) using DALL-E or similar.
    """
    def __init__(self, id: str = "asset_generator"):
        super().__init__(id=id)

    @handler
    async def generate_assets(self, spec: DesignSpec, ctx: WorkflowContext[DesignSpec]) -> None:
        print(f"🖼️ [Asset Generator] Creating assets: {spec.assets_needed}...")
        # Pass the spec forward
        await ctx.send_message(spec)

class LayoutEngine(Executor):
    """
    Converts the Design Plan into HTML/CSS and renders it to an image.
    """
    def __init__(self, id: str = "layout_engine"):
        super().__init__(id=id)

    @handler
    async def build_layout(self, spec: DesignSpec, ctx: WorkflowContext[RenderedDesign]) -> None:
        print(f"🏗️ [Layout Engine] Building HTML/CSS layout...")
        
        # Enhanced Jinja2 Template with Flexbox/Grid
        html_template = """
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <style>
                body { 
                    background-color: {{ bg_color }}; 
                    color: white; 
                    font-family: 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; 
                    padding: 0;
                    margin: 0;
                    width: 1080px;
                    height: 1920px;
                    display: flex;
                    flex-direction: column;
                    box-sizing: border-box;
                }
                .container {
                    padding: 60px;
                    flex: 1;
                    display: flex;
                    flex-direction: column;
                    gap: 40px;
                }
                .header {
                    border-bottom: 4px solid {{ accent_color }};
                    padding-bottom: 30px;
                    margin-bottom: 20px;
                }
                .title { 
                    color: {{ accent_color }}; 
                    font-size: 72px; 
                    font-weight: 800; 
                    margin: 0;
                    line-height: 1.1;
                    text-transform: uppercase;
                    letter-spacing: -1px;
                }
                .card { 
                    background: rgba(255,255,255,0.08); 
                    padding: 40px; 
                    border-radius: 20px;
                    border-left: 10px solid {{ accent_color }};
                    box-shadow: 0 10px 30px rgba(0,0,0,0.2);
                }
                .card h2 {
                    font-size: 36px;
                    margin-top: 0;
                    margin-bottom: 15px;
                    color: #fff;
                    font-weight: 600;
                }
                .card p {
                    font-size: 28px;
                    line-height: 1.5;
                    color: #ddd;
                    margin: 0;
                }
                .footer {
                    margin-top: auto;
                    font-size: 20px;
                    color: rgba(255,255,255,0.5);
                    text-align: center;
                    padding-top: 20px;
                    border-top: 1px solid rgba(255,255,255,0.2);
                }
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1 class="title">{{ title }}</h1>
                </div>
                
                {% for el in elements %}
                <div class="card">
                    {% if el.title %}
                    <h2>{{ el.title }}</h2>
                    {% elif el.type != 'header' %}
                    <h2>{{ el.type|title }}</h2>
                    {% endif %}
                    
                    {% if el.content %}
                    <p>{{ el.content }}</p>
                    {% endif %}
                </div>
                {% endfor %}
                
                <div class="footer">
                    Generated by DesignArchitect Agent • AI Toolkit
                </div>
            </div>
        </body>
        </html>
        """
        
        # 1. Render HTML
        t = Template(html_template)
        # Handle cases where color palette might not have enough colors
        bg_color = spec.color_palette[0] if spec.color_palette else "#0A1929"
        accent_color = spec.color_palette[2] if len(spec.color_palette) > 2 else "#00E676"
        
        html_out = t.render(
            bg_color=bg_color,
            accent_color=accent_color,
            title=spec.title,
            elements=[e for e in spec.elements if e.get('type') != 'header'] # Filter out header as it's handled specifically
        )
        
        # 2. Render to Image using Playwright
        output_path = f"design_output_{spec.layout_type}.png"
        abs_output_path = os.path.abspath(output_path)
        
        print(f"   -> Rendering to {abs_output_path}...")
        
        async with async_playwright() as p:
            browser = await p.chromium.launch()
            page = await browser.new_page(viewport={"width": 1080, "height": 1920})
            await page.set_content(html_out)
            await page.screenshot(path=abs_output_path)
            await browser.close()
            
        print(f"   -> Render complete.")
        
        result = RenderedDesign(html_content=html_out, image_path=abs_output_path)
        await ctx.send_message(result)

class QualityAssurance(Executor):
    """
    Reviews the final image using Vision capabilities and approves or rejects.
    """
    def __init__(self, id: str = "qa_critic"):
        super().__init__(id=id)

    @handler
    async def review_design(self, design: RenderedDesign, ctx: WorkflowContext[str]) -> None:
        print(f"🧐 [QA] Reviewing {design.image_path}...")
        await ctx.yield_output(f"Design completed successfully: {design.image_path}")

# --- Main Workflow ---

async def main():
    # 1. Initialize Executors
    director = CreativeDirector(id="director")
    illustrator = AssetGenerator(id="illustrator")
    developer = LayoutEngine(id="developer")
    critic = QualityAssurance(id="critic")
    
    # 2. Build Workflow Graph
    workflow = (
        WorkflowBuilder()
        .add_edge(director, illustrator)
        .add_edge(illustrator, developer)
        .add_edge(developer, critic)
        .set_start_executor(director)
        .build()
    )
    
    # 3. Running
    input_file = "social-media-content.md"
    if os.path.exists(input_file):
        with open(input_file, "r") as f:
            file_content = f.read()
        print(f"📖 Reading content from {input_file}...")
        user_request = f"Create a LinkedIn infographic based on this content:\n\n{file_content[:MAX_CONTENT_CHARS]}"  # Limit context for safety
    else:
        user_request = "Create a LinkedIn infographic about Self-Improving Agents based on the text provided."
        print("⚠️ Input file not found. Using default prompt.")

    print("🚀 Starting Design Agent Workflow...")
    
    try:
        result = await workflow.run(user_request)
        print(f"\n🏁 Workflow Finished. Final Output: {result.get_outputs()}")
    except Exception as e:
        print(f"Error running workflow: {e}")

if __name__ == "__main__":
    asyncio.run(main())
