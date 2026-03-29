"""
FlowForge AI - Build Autonomous AI Workflows Without Coding

A powerful workflow builder that empowers users to create sophisticated 
AI-powered automation without writing a single line of code.
"""

__version__ = "0.1.0"
__author__ = "mmbeamsplitter"
__license__ = "MIT"

from .flowforge import (
    Workflow,
    WorkflowBlock,
    WorkflowBuilder,
    BlockType,
    ExecutionStatus,
    create_workflow_from_template,
    InputBlock,
    AIProcessBlock,
    DecisionBlock,
    OutputBlock,
)

__all__ = [
    "Workflow",
    "WorkflowBlock",
    "WorkflowBuilder",
    "BlockType",
    "ExecutionStatus",
    "create_workflow_from_template",
    "InputBlock",
    "AIProcessBlock",
    "DecisionBlock",
    "OutputBlock",
]