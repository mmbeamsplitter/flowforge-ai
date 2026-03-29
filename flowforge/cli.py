"""
FlowForge AI CLI
Command-line interface for workflow management
"""

import argparse
import sys
import os
from pathlib import Path


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description="FlowForge AI - Build Autonomous AI Workflows Without Coding",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  flowforge run-ui              Launch web-based workflow builder
  flowforge run examples.py     Run example workflows
  flowforge create workflow.json Create new workflow from template
  flowforge validate workflow.json Validate workflow configuration
  flowforge export workflow.json Export workflow as JSON
        """
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Run UI command
    ui_parser = subparsers.add_parser(
        "run-ui",
        help="Launch the Streamlit web UI"
    )
    ui_parser.add_argument(
        "--host",
        default="0.0.0.0",
        help="Host to bind the UI to"
    )
    ui_parser.add_argument(
        "--port",
        type=int,
        default=8501,
        help="Port to run the UI on"
    )
    
    # Run examples command
    examples_parser = subparsers.add_parser(
        "run",
        help="Run a workflow example"
    )
    examples_parser.add_argument(
        "file",
        help="Python file or workflow JSON to execute"
    )
    
    # Create workflow command
    create_parser = subparsers.add_parser(
        "create",
        help="Create new workflow from template"
    )
    create_parser.add_argument(
        "template",
        choices=["healthcare", "finance", "ecommerce", "empty"],
        help="Template to use"
    )
    create_parser.add_argument(
        "output",
        help="Output JSON file for the workflow"
    )
    
    # Validate workflow command
    validate_parser = subparsers.add_parser(
        "validate",
        help="Validate a workflow configuration"
    )
    validate_parser.add_argument(
        "workflow_file",
        help="Workflow JSON file to validate"
    )
    
    # Export workflow command
    export_parser = subparsers.add_parser(
        "export",
        help="Export workflow to specified format"
    )
    export_parser.add_argument(
        "workflow_file",
        help="Workflow JSON file to export"
    )
    export_parser.add_argument(
        "--format",
        choices=["json", "yaml", "python"],
        default="json",
        help="Export format"
    )
    export_parser.add_argument(
        "--output",
        help="Output file path"
    )
    
    # Info command
    info_parser = subparsers.add_parser(
        "info",
        help="Show FlowForge AI information"
    )
    
    args = parser.parse_args()
    
    if args.command == "run-ui":
        run_ui(args.host, args.port)
    elif args.command == "run":
        run_workflow(args.file)
    elif args.command == "create":
        create_workflow(args.template, args.output)
    elif args.command == "validate":
        validate_workflow(args.workflow_file)
    elif args.command == "export":
        export_workflow(args.workflow_file, args.format, args.output)
    elif args.command == "info":
        show_info()
    else:
        parser.print_help()
        sys.exit(1)


def run_ui(host: str, port: int) -> None:
    """Launch the Streamlit web UI"""
    import subprocess
    
    print(f"🚀 Launching FlowForge AI Web UI...")
    print(f"   Host: {host}")
    print(f"   Port: {port}")
    print(f"   URL: http://{host}:{port}")
    print()
    
    # Launch Streamlit
    subprocess.run([
        "streamlit", "run", "streamlit-ui.py",
        "--server.headless", "true",
        "--server.port", str(port),
        "--server.address", host
    ])


def run_workflow(file: str) -> None:
    """Run a workflow file"""
    import importlib.util
    import json
    
    file_path = Path(file)
    
    if not file_path.exists():
        print(f"❌ Error: File not found: {file}")
        sys.exit(1)
    
    print(f"🚀 Running workflow: {file}")
    print()
    
    if file_path.suffix == ".py":
        # Run Python workflow
        spec = importlib.util.spec_from_file_location("workflow", file)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    elif file_path.suffix == ".json":
        # Run JSON workflow (would need execution implementation)
        with open(file_path, "r") as f:
            workflow_data = json.load(f)
        print(f"Workflow loaded: {workflow_data.get('name', 'Unknown')}")
        print(f"Blocks: {len(workflow_data.get('blocks', []))}")
        print()
        print("⚠️  Note: JSON workflow execution requires OPENAI_API_KEY to be set")
    else:
        print(f"❌ Error: Unsupported file format: {file_path.suffix}")
        sys.exit(1)


def create_workflow(template: str, output: str) -> None:
    """Create new workflow from template"""
    import json
    from datetime import datetime
    
    templates = {
        "healthcare": {
            "name": "Clinical Documentation Workflow",
            "description": "Automated clinical documentation and coding workflow",
            "blocks": [
                {
                    "id": "clinical_notes",
                    "type": "input",
                    "name": "Clinical Notes Input",
                    "config": {"type": "manual"},
                    "next_blocks": ["extract_diagnoses"]
                },
                {
                    "id": "extract_diagnoses",
                    "type": "ai_process",
                    "name": "Extract Diagnoses",
                    "config": {
                        "prompt": "Extract diagnoses from clinical notes",
                        "model": "gpt-3.5-turbo"
                    },
                    "next_blocks": ["code_procedures"]
                }
            ]
        },
        "finance": {
            "name": "Financial Reporting Workflow",
            "description": "Automated financial report generation",
            "blocks": []
        },
        "ecommerce": {
            "name": "Customer Support Workflow",
            "description": "Automated customer support responses",
            "blocks": []
        },
        "empty": {
            "name": "New Workflow",
            "description": "Empty workflow template",
            "blocks": []
        }
    }
    
    template_data = templates.get(template, templates["empty"])
    template_data["created_at"] = datetime.utcnow().isoformat()
    
    # Add model config to ai_process blocks
    for block in template_data.get("blocks", []):
        if block.get("type") == "ai_process":
            block.setdefault("config", {}).setdefault("model", "gpt-3.5-turbo")
    
    with open(output, 'w') as f:
        json.dump(template_data, f, indent=2, default=str)
    
    print(f"✅ Created workflow from template '{template}'")
    print(f"   Output: {output}")
    print(f"   Name: {template_data['name']}")
    print(f"   Blocks: {len(template_data.get('blocks', []))}")


def validate_workflow(workflow_file: str) -> None:
    """Validate a workflow configuration"""
    import json
    
    file_path = Path(workflow_file)
    
    if not file_path.exists():
        print(f"❌ Error: File not found: {workflow_file}")
        sys.exit(1)
    
    print(f"🔍 Validating workflow: {workflow_file}")
    print()
    
    try:
        with open(file_path, 'r') as f:
            workflow_data = json.load(f)
    except json.JSONDecodeError as e:
        print(f"❌ Invalid JSON: {e}")
        sys.exit(1)
    
    issues = []
    warnings = []
    
    # Check required fields
    if not workflow_data.get("name"):
        issues.append("Missing 'name' field")
    
    if not workflow_data.get("blocks"):
        issues.append("Missing or empty 'blocks' array")
    
    # Validate blocks
    for i, block in enumerate(workflow_data.get("blocks", [])):
        if not block.get("id"):
            issues.append(f"Block {i}: missing 'id'")
        
        if not block.get("type"):
            issues.append(f"Block {i}: missing 'type'")
        
        if block.get("type") == "ai_process":
            config = block.get("config", {})
            if not config.get("prompt"):
                warnings.append(f"Block {i} ({block.get('id')}): AI block missing 'prompt'")
    
    # Display results
    if issues:
        print(f"❌ Validation Failed - {len(issues)} error(s) found:")
        for issue in issues:
            print(f"   • {issue}")
        sys.exit(1)
    
    if warnings:
        print(f"⚠️  Validation Passed - {len(warnings)} warning(s):")
        for warning in warnings:
            print(f"   • {warning}")
    else:
        print("✅ Validation Passed - No issues found!")
    
    print()
    print(f"Workflow Summary:")
    print(f"   Name: {workflow_data.get('name', 'Unknown')}")
    print(f"   Description: {workflow_data.get('description', 'N/A')}")
    print(f"   Total Blocks: {len(workflow_data.get('blocks', []))}")


def export_workflow(workflow_file: str, format: str, output: str) -> None:
    """Export workflow to specified format"""
    import json
    import yaml
    
    file_path = Path(workflow_file)
    
    if not file_path.exists():
        print(f"❌ Error: File not found: {workflow_file}")
        sys.exit(1)
    
    with open(file_path, 'r') as f:
        workflow_data = json.load(f)
    
    output_path = output or f"{file_path.stem}.{format}"
    
    if format == "json":
        with open(output_path, 'w') as f:
            json.dump(workflow_data, f, indent=2, default=str)
    elif format == "yaml":
        with open(output_path, 'w') as f:
            yaml.dump(workflow_data, f, default_flow_style=False)
    elif format == "python":
        # Generate Python code representation
        code = f'''# Workflow: {workflow_data.get('name')}
# Generated by FlowForge AI

from flowforge import WorkflowBuilder

workflow = WorkflowBuilder(
    "{workflow_data.get('name', 'workflow')}",
    "{workflow_data.get('description', '')}"
)
'''
        with open(output_path, 'w') as f:
            f.write(code)
    
    print(f"✅ Exported workflow to: {output_path}")


def show_info() -> None:
    """Show FlowForge AI information"""
    print("=" * 70)
    print("FlowForge AI")
    print("Build Autonomous AI Workflows Without Coding")
    print("=" * 70)
    print()
    print("Version: 0.1.0")
    print("Python:", sys.version.split()[0])
    print("Installation:", os.path.dirname(__file__))
    print()
    print("Environment:")
    print(f"  OPENAI_API_KEY: {'✅ Set' if os.getenv('OPENAI_API_KEY') else '❌ Not set'}")
    print()
    print("Available Commands:")
    print("  flowforge run-ui              Launch web-based workflow builder")
    print("  flowforge run examples.py     Run example workflows")
    print("  flowforge create template output.json")
    print("  flowforge validate workflow.json")
    print("  flowforge export workflow.json --format json")
    print()
    print("Documentation: https://github.com/mmbeamsplitter/flowforge-ai")
    print()


if __name__ == "__main__":
    main()