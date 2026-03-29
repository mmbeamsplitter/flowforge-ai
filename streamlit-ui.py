"""
FlowForge AI - Web UI
Streamlit-based visual workflow builder interface
"""

import streamlit as st
import json
import os
from datetime import datetime
from typing import Dict, List, Any

from flowforge import (
    WorkflowBuilder,
    Workflow,
    BlockType,
    create_workflow_from_template,
    InputBlock,
    AIProcessBlock,
    DecisionBlock,
    OutputBlock
)


# Page configuration
st.set_page_config(
    page_title="FlowForge AI - Workflow Builder",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        margin-bottom: 1rem;
    }
    .block-card {
        border: 2px solid #ddd;
        border-radius: 10px;
        padding: 15px;
        margin: 10px 0;
        background-color: #f8f9fa;
    }
    .info-box {
        background-color: #e3f2fd;
        border-left: 5px solid #2196F3;
        padding: 15px;
        margin: 10px 0;
    }
    .success-box {
        background-color: #e8f5e9;
        border-left: 5px solid #4CAF50;
        padding: 15px;
        margin: 10px 0;
    }
</style>
""", unsafe_allow_html=True)


def initialize_session_state():
    """Initialize session state variables"""
    if 'workflow' not in st.session_state:
        st.session_state.workflow = None
    if 'blocks' not in st.session_state:
        st.session_state.blocks = []
    if 'block_id_counter' not in st.session_state:
        st.session_state.block_id_counter = 0
    if 'workflow_name' not in st.session_state:
        st.session_state.workflow_name = ""
    if 'workflow_description' not in st.session_state:
        st.session_state.workflow_description = ""


def generate_block_id() -> str:
    """Generate unique block ID"""
    st.session_state.block_id_counter += 1
    return f"block_{st.session_state.block_id_counter}"


def render_block_card(block: Dict[str, Any], index: int) -> None:
    """Render a single workflow block as a card"""
    block_type = block.get('type', 'unknown')
    name = block.get('name', f'Block {index + 1}')
    config = block.get('config', {})
    
    # Emoji for block type
    type_emojis = {
        'input': '📥',
        'ai_process': '🤖',
        'decision': '🔀',
        'output': '📤',
        'loop': '🔄',
        'parallel': '⚡'
    }
    
    emoji = type_emojis.get(block_type, '📦')
    
    with st.container():
        st.markdown(f"""
        <div class="block-card">
            <h3>{emoji} {name}</h3>
            <p><strong>Type:</strong> {block_type}</p>
        </div>
        """, unsafe_allow_html=True)
        
        with st.expander("Configuration"):
            st.json(config)


def render_template_gallery() -> None:
    """Render workflow template gallery"""
    st.markdown("### 📚 Workflow Templates")
    st.markdown("Start with a pre-built template:")
    
    templates = [
        {
            "id": "healthcare_clinical_docs",
            "name": "Clinical Documentation (Healthcare)",
            "description": "Automated extraction of diagnoses, coding, and clinical note generation",
            "icon": "🏥"
        },
        {
            "id": "finance_reporting",
            "name": "Financial Reporting (Finance)",
            "description": "Automated quarterly report generation with AI-powered insights",
            "icon": "📊"
        },
        {
            "id": "ecommerce_support",
            "name": "Customer Support (E-commerce)",
            "description": "Automated customer inquiry classification and response generation",
            "icon": "🛒"
        }
    ]
    
    cols = st.columns(len(templates))
    for i, template in enumerate(templates):
        with cols[i]:
            with st.container():
                st.markdown(f"""
                <div class="block-card" style="text-align: center;">
                    <h2>{template['icon']}</h2>
                    <h3>{template['name']}</h3>
                    <p>{template['description']}</p>
                </div>
                """, unsafe_allow_html=True)
                
                if st.button(f"Use Template", key=f"template_{template['id']}"):
                    try:
                        workflow = create_workflow_from_template(template['id'], {})
                        blocks = [{'id': k, **v.model_dump()} for k, v in workflow.blocks.items()]
                        st.session_state.blocks = blocks
                        st.session_state.workflow_name = workflow.name
                        st.session_state.workflow_description = workflow.description
                        st.success(f"Loaded template: {template['name']}")
                    except Exception as e:
                        st.error(f"Error loading template: {str(e)}")


def render_block_builder() -> None:
    """Render block builder panel"""
    st.markdown("### ➕ Add Workflow Block")
    
    col1, col2 = st.columns(2)
    
    with col1:
        block_type = st.selectbox(
            "Block Type",
            options=[
                ("📥 Input Block", "input"),
                ("🤖 AI Processing Block", "ai_process"),
                ("🔀 Decision Block", "decision"),
                ("📤 Output Block", "output")
            ],
            key="block_type_select"
        )
    
    with col2:
        block_name = st.text_input("Block Name", placeholder="Enter block name", key="block_name_input")
    
    st.markdown("---")
    
    block_type_str = block_type[1] if isinstance(block_type, tuple) else block_type
    
    if block_type_str == "input":
        render_input_block_config()
    elif block_type_str == "ai_process":
        render_ai_process_config()
    elif block_type_str == "decision":
        render_decision_config()
    elif block_type_str == "output":
        render_output_config()
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Add Block", type="primary", key="add_block_btn"):
            add_block(block_type_str)
    
    with col2:
        if st.button("Clear Workflow", key="clear_workflow_btn"):
            st.session_state.blocks = []
            st.session_state.workflow_name = ""
            st.session_state.workflow_description = ""
            st.warning("Workflow cleared")


def render_input_block_config() -> None:
    """Render input block configuration"""
    input_type = st.selectbox(
        "Input Type",
        options=["manual", "api", "database"],
        key="input_type"
    )
    
    if input_type == "api":
        st.text_input("API Endpoint", placeholder="https://api.example.com/data", key="input_api_url")
        st.text_input("API Headers (JSON)", placeholder='{"Authorization": "Bearer token"}', key="input_api_headers")
    elif input_type == "database":
        st.text_input("Table Name", placeholder="table_name", key="input_db_table")
        st.text_area("Query", placeholder="SELECT * FROM table WHERE condition = ?", key="input_db_query")
    else:
        st.text_area("Sample Data (JSON)", placeholder='{"key": "value"}', key="input_sample_data")


def render_ai_process_config() -> None:
    """Render AI processing block configuration"""
    model = st.selectbox(
        "AI Model",
        options=["gpt-3.5-turbo", "gpt-4-turbo", "gpt-4", "claude-3-opus", "claude-3-sonnet"],
        key="ai_model"
    )
    
    system_msg = st.text_area(
        "System Message",
        placeholder="You are a helpful AI assistant specializing in...",
        key="ai_system_msg"
    )
    
    prompt = st.text_area(
        "Prompt",
        placeholder="Process the input data according to these instructions...",
        key="ai_prompt"
    )
    
    temperature = st.slider(
        "Temperature",
        min_value=0.0,
        max_value=1.0,
        value=0.7,
        step=0.1,
        key="ai_temperature"
    )


def render_decision_config() -> None:
    """Render decision block configuration"""
    evaluate_block = st.selectbox(
        "Evaluate Block",
        options=[],
        key="decision_evaluate_block"
    )
    
    expected_value = st.text_input(
        "Expected Value",
        placeholder="Value that equals true",
        key="decision_expected"
    )
    
    condition = st.text_area(
        "Condition Logic",
        placeholder="Optional JavaScript expression for complex conditions",
        key="decision_condition"
    )


def render_output_config() -> None:
    """Render output block configuration"""
    output_type = st.selectbox(
        "Output Type",
        options=["manual", "api", "database", "email"],
        key="output_type"
    )
    
    if output_type == "api":
        st.text_input("API Endpoint", placeholder="https://api.example.com/endpoint", key="output_api_url")
        st.text_area("Request Body (JSON)", placeholder='{"result": "data"}', key="output_api_body")
    elif output_type == "database":
        st.text_input("Table Name", placeholder="table_name", key="output_db_table")
    elif output_type == "email":
        st.text_input("Email Address", placeholder="recipient@example.com", key="output_email")
        st.text_input("Subject Line", placeholder="Workflow Results", key="output_subject")


def add_block(block_type: str) -> None:
    """Add a block to the workflow"""
    block_id = generate_block_id()
    
    config = {}
    
    # Collect configuration based on block type
    if block_type == "input":
        config = {
            "type": st.session_state.get("input_type", "manual"),
            "source": st.session_state.get("input_api_url", ""),
            "sample_data": st.session_state.get("input_sample_data", "{}")
        }
    elif block_type == "ai_process":
        config = {
            "model": st.session_state.get("ai_model", "gpt-3.5-turbo"),
            "prompt": st.session_state.get("ai_prompt", ""),
            "system_message": st.session_state.get("ai_system_msg", ""),
            "temperature": st.session_state.get("ai_temperature", 0.7)
        }
    elif block_type == "decision":
        config = {
            "evaluate_block": st.session_state.get("decision_evaluate_block", ""),
            "expected_value": st.session_state.get("decision_expected", ""),
            "condition": st.session_state.get("decision_condition", "")
        }
    elif block_type == "output":
        config = {
            "destination": st.session_state.get("output_api_url", ""),
            "type": st.session_state.get("output_type", "manual"),
            "email": st.session_state.get("output_email", "")
        }
    
    block = {
        "id": block_id,
        "type": block_type,
        "name": st.session_state.get("block_name_input", f"Block {len(st.session_state.blocks) + 1}"),
        "config": config,
        "next_blocks": []
    }
    
    st.session_state.blocks.append(block)
    st.success(f"Added block: {block['name']}")


def render_workflow_canvas() -> None:
    """Render the workflow canvas showing all blocks"""
    st.markdown("### 🎨 Workflow Canvas")
    
    if not st.session_state.blocks:
        st.info("No blocks added yet. Add your first block using the panel on the left.")
        return
    
    for i, block in enumerate(st.session_state.blocks):
        with st.container():
            render_block_card(block, i)
            
            # Arrow to next block
            if i < len(st.session_state.blocks) - 1:
                st.markdown("<div style='text-align: center; font-size: 2rem;'>↓</div>", unsafe_allow_html=True)


def render_workflow_info() -> None:
    """Render workflow metadata input"""
    st.markdown("### ℹ️ Workflow Information")
    
    st.session_state.workflow_name = st.text_input(
        "Workflow Name",
        value=st.session_state.workflow_name,
        placeholder="Enter workflow name",
        key="workflow_name_field"
    )
    
    st.session_state.workflow_description = st.text_area(
        "Description",
        value=st.session_state.workflow_description,
        placeholder="Describe what this workflow does",
        key="workflow_desc_field"
    )


def render_export_import() -> None:
    """Render export and import options"""
    st.markdown("### 📦 Export / Import")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("Export Workflow JSON", key="export_btn"):
            if st.session_state.blocks:
                workflow_data = {
                    "name": st.session_state.workflow_name,
                    "description": st.session_state.workflow_description,
                    "blocks": st.session_state.blocks,
                    "created_at": datetime.utcnow().isoformat()
                }
                st.download_button(
                    label="Download JSON",
                    data=json.dumps(workflow_data, indent=2, default=str),
                    file_name=f"{st.session_state.workflow_name or 'workflow'}.json",
                    mime="application/json",
                    key="download_json"
                )
            else:
                st.warning("No workflow to export")
    
    with col2:
        uploaded_file = st.file_uploader("Import Workflow JSON", type=['json'], key="import_json")
        if uploaded_file:
            try:
                data = json.load(uploaded_file)
                st.session_state.workflow_name = data.get("name", "")
                st.session_state.workflow_description = data.get("description", "")
                st.session_state.blocks = data.get("blocks", [])
                st.success("Workflow imported successfully!")
            except Exception as e:
                st.error(f"Error importing workflow: {str(e)}")


def render_execution_panel() -> None:
    """Render workflow execution panel"""
    st.markdown("### ▶️ Execute Workflow")
    
    if not st.session_state.blocks:
        st.warning("Add blocks to execute workflow")
        return
    
    # Check for API key
    api_key = os.getenv("OPENAI_API_KEY")
    has_api_key = api_key and api_key != "your-api-key-here"
    
    if not has_api_key:
        st.error("⚠️ OPENAI_API_KEY not set. AI blocks will not work.")
        st.markdown(`
        <div class="info-box">
            <strong>To enable AI block execution:</strong>
            <pre>
export OPENAI_API_KEY='your-key-here'
python streamlit-ui.py
            </pre>
        </div>
        """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("Execute Workflow", type="primary", key="execute_workflow_btn", disabled=not has_api_key):
            st.info("⚠️ Workflow execution requires implementation with actual workflow.run()")
    
    with col2:
        if st.button("Validate Workflow", key="validate_workflow_btn"):
            issues = validate_workflow()
            if issues:
                st.warning(f"Found {len(issues)} issue(s):")
                for issue in issues:
                    st.markdown(f"• {issue}")
            else:
                st.success("✅ Workflow is valid and ready!")


def validate_workflow() -> List[str]:
    """Validate workflow configuration"""
    issues = []
    
    if not st.session_state.blocks:
        issues.append("No blocks in workflow")
        return issues
    
    # Check if workflow has a name
    if not st.session_state.workflow_name:
        issues.append("Workflow name is missing")
    
    # Check for AI blocks without configured prompts
    for block in st.session_state.blocks:
        if block.get('type') == 'ai_process':
            config = block.get('config', {})
            if not config.get('prompt'):
                issues.append(f"Block '{block.get('name')}' missing AI prompt")
    
    # Check if blocks are properly sequenced (simplified check)
    if len(st.session_state.blocks) > 1:
        # In a real implementation, check next_blocks connectivity
        pass
    
    return issues


def render_sidebar() -> None:
    """Render sidebar navigation"""
    with st.sidebar:
        st.markdown("# 🚀 FlowForge AI")
        st.markdown("Build Autonomous AI Workflows Without Coding")
        
        st.markdown("---")
        
        # Template gallery always visible
        render_template_gallery()
        
        st.markdown("---")
        
        # Workflow info
        render_workflow_info()
        
        st.markdown("---")
        
        # Block builder
        render_block_builder()
        
        st.markdown("---")
        
        # Export/Import
        render_export_import()


def render_main_content() -> None:
    """Render main content area"""
    # Workflow canvas
    render_workflow_canvas()
    
    st.markdown("---")
    
    # Execution panel
    render_execution_panel()


def main():
    """Main application entry point"""
    initialize_session_state()
    
    # Render layout
    render_sidebar()
    render_main_content()
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: gray;'>
        Built with ❤️ using Streamlit | 
        <a href='https://github.com/mmbeamsplitter/flowforge-ai'>GitHub</a>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()