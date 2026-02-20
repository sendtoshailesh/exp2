# 🎨 DesignArchitect — AI-Powered Visual Content Generator

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Azure AI](https://img.shields.io/badge/Azure%20AI-Inference-0078d4.svg)](https://learn.microsoft.com/en-us/azure/ai-studio/)
[![Playwright](https://img.shields.io/badge/Playwright-Rendering-2EAD33.svg)](https://playwright.dev/)

> **Autonomously generate production-ready visual content — infographics, social media carousels, and diagrams — from plain text or Markdown, using a coordinated multi-agent AI workflow.**

---

## 📋 Table of Contents

- [About](#about)
- [Features](#features)
- [Architecture](#architecture)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [Project Structure](#project-structure)
- [Examples](#examples)
- [Contributing](#contributing)
- [License](#license)
- [Acknowledgements](#acknowledgements)

---

## About

**DesignArchitect** treats design as code. Instead of generating pixel-perfect images from scratch (where AI hallucinates), it converts textual design specifications into structured HTML/CSS, renders them with a headless browser, and performs automated quality review — all driven by a pipeline of specialized AI agents.

**Core Philosophy:** _Design as Code_ — generate HTML/CSS layouts, render them to pixel-perfect images, and keep everything editable.

Demonstrated use case: generating a LinkedIn infographic on the topic of *Self-Improving Coding Agents* from a Markdown content file.

---

## Features

- 🤖 **Multi-agent workflow** — Creative Director → Asset Generator → Layout Engine → QA Critic
- 🧠 **AI-powered layout planning** — GPT-4o interprets text and outputs a structured JSON design specification
- 🖼️ **High-fidelity rendering** — HTML/CSS layouts rendered to PNG via Playwright (headless Chromium)
- 🎨 **Dynamic theming** — color palettes and typography injected at runtime via Jinja2 templates
- ✅ **Automated quality review** — Vision model checks readability, contrast, and alignment
- 🔁 **Graceful fallback** — works offline with mock data when no AI credentials are present
- 📐 **1080×1920 vertical format** — optimized for LinkedIn and Instagram
- 🔍 **OpenTelemetry tracing** — integrated with the VS Code AI Toolkit extension for observability

---

## Architecture

```
User Input (Text / Markdown)
         │
         ▼
┌─────────────────────┐
│  Creative Director  │  ← GPT-4o: interprets content, outputs JSON design spec
└─────────────────────┘
         │ DesignSpec
         ▼
┌─────────────────────┐
│   Asset Generator   │  ← Prepares icons & illustrations (DALL-E / passthrough)
└─────────────────────┘
         │ DesignSpec
         ▼
┌─────────────────────┐
│    Layout Engine    │  ← Jinja2 HTML/CSS template + Playwright screenshot
└─────────────────────┘
         │ RenderedDesign
         ▼
┌─────────────────────┐
│  Quality Assurance  │  ← Vision model review; approves or triggers rework
└─────────────────────┘
         │
         ▼
  Final Image (PNG)
```

Each agent is an `Executor` built on the **Agent Framework** (`agent-framework-core` / `agent-framework-azure-ai`), communicating through typed `WorkflowContext` messages.

---

## Prerequisites

| Requirement | Version |
|---|---|
| Python | 3.10 or higher |
| pip | Latest recommended |
| Chromium (via Playwright) | Auto-installed |
| Azure AI Inference endpoint | For AI features (optional) |

---

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/sendtoshailesh/exp2.git
cd exp2
```

### 2. Create and activate a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate        # macOS / Linux
# .venv\Scripts\activate         # Windows
```

### 3. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 4. Install Playwright browser

```bash
playwright install chromium
```

---

## Configuration

The agent reads credentials from environment variables. Copy the template below into a `.env` file (never commit this file — it is already included in `.gitignore`).

```bash
# Azure AI Inference (required for AI-powered design generation)
AZURE_AI_INFERENCE_ENDPOINT=https://models.inference.ai.azure.com
AZURE_AI_INFERENCE_CREDENTIAL=your_key_here

# Alternative: GitHub Models token (used as fallback)
GITHUB_TOKEN=your_github_token_here
```

> **Tip:** If neither variable is set, the agent falls back to pre-built mock data so you can test the rendering pipeline without any credentials.

---

## Usage

### Run the default workflow

```bash
python agent.py
```

The agent reads `social-media-content.md` (if present) as input, generates a design plan, renders an HTML/CSS layout, and saves the final image as `design_output_infographic.png`.

### Provide your own content

Replace the contents of `social-media-content.md` with your own Markdown text, or point the agent to a different file by editing the `input_file` variable in `agent.py`:

```python
input_file = "your-content.md"
```

### Expected output

```
📖 Reading content from social-media-content.md...
🚀 Starting Design Agent Workflow...
🎨 [Creative Director] Planning design for: Create a LinkedIn infographic...
🖼️ [Asset Generator] Creating assets: [...]
🏗️ [Layout Engine] Building HTML/CSS layout...
   -> Rendering to /path/to/design_output_infographic.png...
   -> Render complete.
🧐 [QA] Reviewing /path/to/design_output_infographic.png...
🏁 Workflow Finished.
```

---

## Project Structure

```
exp2/
├── agent.py                    # Main multi-agent workflow
├── requirements.txt            # Python dependencies
├── social-media-content.md     # Sample input: LinkedIn/Twitter/Instagram copy
├── infographic-design-spec.md  # Detailed visual design specification
├── designer-agent-spec.md      # Agent architecture & component specification
├── campaign-quick-reference.md # Social media campaign quick-reference guide
├── input-urls.txt              # Source URLs for content research
├── design_output_infographic.png  # Sample rendered output
└── README.md                   # This file
```

---

## Examples

### Sample rendered infographic

![Sample infographic output](design_output_infographic.png)

*Generated from `social-media-content.md` using the mock-data fallback (no credentials required).*

### Design spec format (JSON)

The `CreativeDirector` agent outputs a plan like this:

```json
{
  "title": "Self-Improving Agents",
  "layout_type": "infographic",
  "color_palette": ["#0A1929", "#1976D2", "#00E676"],
  "elements": [
    { "type": "header",  "title": "Self-Improving Agents",  "content": "Framework for growth" },
    { "type": "section", "title": "The Problem",            "content": "Ad-hoc prompting doesn't scale." },
    { "type": "section", "title": "The Solution",           "content": "Use AGENTS.md for repo memory and Skills for reusable workflows." }
  ],
  "assets_needed": ["robot_icon.png", "brain_icon.png"]
}
```

---

## Contributing

Contributions are welcome! Please follow these steps:

1. **Fork** this repository and create a feature branch:
   ```bash
   git checkout -b feature/your-feature-name
   ```
2. **Make your changes** and ensure they work with both the mock fallback and a live AI endpoint.
3. **Commit** with a clear, descriptive message:
   ```bash
   git commit -m "feat: add carousel layout template"
   ```
4. **Push** your branch and open a **Pull Request** against `main`.
5. Describe what your PR changes and why.

### Code style

- Follow [PEP 8](https://peps.python.org/pep-0008/) for Python code.
- Use type hints where possible.
- Add docstrings to new classes and public methods.

### Reporting bugs

Please open an [issue](https://github.com/sendtoshailesh/exp2/issues) and include:
- Python version and OS
- Steps to reproduce
- Expected vs. actual behavior
- Relevant error output

---

## License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

## Acknowledgements

- [Azure AI Inference SDK](https://learn.microsoft.com/en-us/python/api/overview/azure/ai-inference-readme) — LLM and vision capabilities
- [Playwright for Python](https://playwright.dev/python/) — headless browser rendering
- [Jinja2](https://jinja.palletsprojects.com/) — HTML/CSS templating
- [Agent Framework](https://github.com/microsoft/agentframework) — multi-agent orchestration
- [OpenTelemetry](https://opentelemetry.io/) — observability and tracing
- Original content concept: *Self-Improving Coding Agents* series

---

<p align="center">
  Built with ❤️ using Azure AI · Playwright · Python
</p>
