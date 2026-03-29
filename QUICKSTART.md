# Quick Start Guide

Get started with FlowForge AI in 5 minutes.

## Installation

```bash
# Clone the repository
git clone https://github.com/mmbeamsplitter/flowforge-ai.git
cd flowforge-ai

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Set Up API Key

```bash
# Copy example environment file
cp .env.example .env

# Edit .env and add your OpenAI API key
# OPENAI_API_KEY=sk-your-key-here
```

## Launch the Web UI

```bash
streamlit run streamlit-ui.py
```

The UI will open at http://localhost:8501

## Create Your First Workflow

1. **Launch the UI**: Run `streamlit run streamlit-ui.py`
2. **Choose Template**: Select a pre-built template from the sidebar
3. **Customize**: Add or modify blocks as needed
4. **Test**: Click "Validate Workflow" to check your setup
5. **Export**: Save your workflow as JSON for reuse

## Example: Healthcare Clinical Documentation

```python
from flowforge import WorkflowBuilder

workflow = WorkflowBuilder(
    "clinical_doc",
    "Clinical Documentation",
    "Automated clinical documentation and coding"
)

workflow.add_input("notes", "Clinical Notes")
workflow.add_ai_process(
    "extract_diagnoses",
    "Extract Diagnoses",
    "Extract diagnoses from clinical notes",
    model="gpt-3.5-turbo"
)
workflow.add_ai_process(
    "code_procedures",
    "Generate ICD-10 Codes",
    "Generate medical codes",
    model="gpt-4-turbo"
)
workflow.add_output("ehr_write", "Write to EHR")

result = workflow.build()
# workflow.execute(context)
```

## CLI Usage

```bash
# Launch web UI
flowforge run-ui

# Run example workflows
flowforge run examples.py

# Create workflow from template
flowforge create healthcare my_workflow.json

# Validate workflow
flowforge validate my_workflow.json

# Get system info
flowforge info
```

## Next Steps

- 📖 Read the full [README.md](README.md)
- 🎮 Explore [examples.py](examples.py)
- 🎨 Use the web UI: `streamlit run streamlit-ui.py`
- 📚 Check workflow templates in the UI gallery

## Troubleshooting

**OPENAI_API_KEY Error**: Set your API key in `.env` file:
```bash
echo "OPENAI_API_KEY=sk-your-key" >> .env
```

**Import Error**: Ensure virtual environment is activated:
```bash
source venv/bin/activate
```

**Streamlit Not Found**: Install with pip:
```bash
pip install streamlit
```

---

Need help? Check the [documentation](https://github.com/mmbeamsplitter/flowforge-ai/wiki) or [open an issue](https://github.com/mmbeamsplitter/flowforge-ai/issues).