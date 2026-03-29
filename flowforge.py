"""
FlowForge AI - Autonomous Workflow Builder
Core workflow orchestration engine
"""

import asyncio
import json
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Callable
from dataclasses import dataclass, field
from concurrent.futures import ThreadPoolExecutor

from pydantic import BaseModel, Field


class BlockType(str, Enum):
    """Types of workflow blocks"""
    INPUT = "input"
    AI_PROCESS = "ai_process"
    DECISION = "decision"
    OUTPUT = "output"
    LOOP = "loop"
    PARALLEL = "parallel"


class ExecutionStatus(str, Enum):
    """Status of workflow execution"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    PAUSED = "paused"


@dataclass
class BlockResult:
    """Result from executing a workflow block"""
    block_id: str
    status: ExecutionStatus
    data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat())


class WorkflowBlock(BaseModel):
    """A single block in a workflow"""
    id: str
    type: BlockType
    name: str
    config: Dict[str, Any] = Field(default_factory=dict)
    next_blocks: List[str] = Field(default_factory=list)
    
    def execute(self, context: Dict[str, Any]) -> BlockResult:
        """Execute the block with given context"""
        raise NotImplementedError


class InputBlock(WorkflowBlock):
    """Block that receives input data"""
    def execute(self, context: Dict[str, Any]) -> BlockResult:
        try:
            source = self.config.get("source")
            input_type = self.config.get("type", "manual")
            
            if input_type == "manual":
                # Manually provided input
                data = self.config.get("data", {})
            elif input_type == "api":
                # Fetch from API endpoint
                data = self._fetch_from_api(source, context)
            elif input_type == "database":
                # Query database
                data = self._query_database(source, context)
            else:
                data = {}
            
            context[self.id] = data
            
            return BlockResult(
                block_id=self.id,
                status=ExecutionStatus.COMPLETED,
                data=data
            )
        except Exception as e:
            return BlockResult(
                block_id=self.id,
                status=ExecutionStatus.FAILED,
                error=str(e)
            )
    
    def _fetch_from_api(self, url: str, context: Dict[str, Any]) -> Dict:
        """Fetch data from API endpoint"""
        import requests
        params = {k: v for k, v in context.items() if isinstance(v, (str, int, float))}
        response = requests.get(url, params=params)
        response.raise_for_status()
        return response.json()
    
    def _query_database(self, query: str, context: Dict[str, Any]) -> Dict:
        """Query database"""
        # Simplified implementation - would use SQLAlchemy in production
        return {"data": context.get("query_result", {})}


class AIProcessBlock(WorkflowBlock):
    """Block that processes data with AI"""
    def execute(self, context: Dict[str, Any]) -> BlockResult:
        try:
            import os
            import openai
            
            model = self.config.get("model", "gpt-3.5-turbo")
            prompt = self.config.get("prompt", "")
            input_data = context.get(self.config.get("input_source", ""), {})
            
            # Prepare system message
            system_message = self.config.get("system_message", 
                "You are a helpful AI assistant. Process the input according to the prompt.")
            
            # Create messages for the API call
            messages = [
                {"role": "system", "content": system_message},
                {"role": "user", "content": f"{prompt}\n\nInput data: {json.dumps(input_data, indent=2)}"}
            ]
            
            # Call OpenAI API
            client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
            response = client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=self.config.get("temperature", 0.7)
            )
            
            result = response.choices[0].message.content
            
            # Try to parse as JSON
            try:
                parsed_result = json.loads(result)
            except:
                parsed_result = {"text": result}
            
            context[self.id] = parsed_result
            
            return BlockResult(
                block_id=self.id,
                status=ExecutionStatus.COMPLETED,
                data=parsed_result
            )
        except Exception as e:
            return BlockResult(
                block_id=self.id,
                status=ExecutionStatus.FAILED,
                error=str(e)
            )


class DecisionBlock(WorkflowBlock):
    """Block that makes conditional decisions"""
    def execute(self, context: Dict[str, Any]) -> BlockResult:
        try:
            condition = self.config.get("condition", "")
            evaluate_block = self.config.get("evaluate_block")
            expected_value = self.config.get("expected_value")
            
            # Get value to evaluate
            value = context.get(evaluate_block, {})
            
            if isinstance(value, dict):
                # Simple evaluation for dict
                result = bool(value)
            elif value == expected_value:
                # Exact match
                result = True
            elif isinstance(value, (int, float, bool)):
                # Boolean evaluation
                result = bool(value)
            else:
                # String comparison
                result = str(value).lower() == str(expected_value).lower()
            
            context[self.id] = {
                "condition_met": result,
                "branch": "true" if result else "false"
            }
            
            return BlockResult(
                block_id=self.id,
                status=ExecutionStatus.COMPLETED,
                data={"branch": "true" if result else "false"}
            )
        except Exception as e:
            return BlockResult(
                block_id=self.id,
                status=ExecutionStatus.FAILED,
                error=str(e)
            )


class OutputBlock(WorkflowBlock):
    """Block that outputs results"""
    def execute(self, context: Dict[str, Any]) -> BlockResult:
        try:
            destination = self.config.get("destination")
            output_type = self.config.get("type", "manual")
            
            # Get data from previous block or context
            source_block = self.config.get("source_block")
            if source_block:
                data = context.get(source_block, {})
            else:
                # Combine all block outputs
                data = {k: v for k, v in context.items() if not k.startswith("_")}
            
            if output_type == "api":
                # Send to API endpoint
                response = self._send_to_api(destination, data, context)
            elif output_type == "database":
                # Write to database
                response = self._write_to_database(destination, data, context)
            elif output_type == "email":
                # Send email
                response = self._send_email(data, context)
            else:
                # Manual output
                response = {"output": data}
            
            return BlockResult(
                block_id=self.id,
                status=ExecutionStatus.COMPLETED,
                data=response
            )
        except Exception as e:
            return BlockResult(
                block_id=self.id,
                status=ExecutionStatus.FAILED,
                error=str(e)
            )
    
    def _send_to_api(self, url: str, data: Dict, context: Dict) -> Dict:
        """Send data to API endpoint"""
        import requests
        response = requests.post(url, json=data)
        response.raise_for_status()
        return response.json()
    
    def _write_to_database(self, table: str, data: Dict, context: Dict) -> Dict:
        """Write data to database"""
        # Simplified - would use SQLAlchemy in production
        return {"status": "success", "table": table, "records": len(data)}
    
    def _send_email(self, data: Dict, context: Dict) -> Dict:
        """Send email notification"""
        # Simplified - would use SMTP in production
        return {"status": "email_sent", "data": str(data)}


class Workflow(BaseModel):
    """Complete workflow definition"""
    id: str
    name: str
    description: str = ""
    blocks: Dict[str, WorkflowBlock] = Field(default_factory=dict)
    start_block_id: str = ""
    status: ExecutionStatus = ExecutionStatus.PENDING
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
    updated_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
    
    def execute(self, initial_context: Optional[Dict[str, Any]] = None) -> Dict[str, BlockResult]:
        """Execute the complete workflow"""
        results = {}
        context = initial_context or {}
        
        try:
            self.status = ExecutionStatus.RUNNING
            current_block_id = self.start_block_id
            
            # Simple sequential execution
            while current_block_id:
                block = self.blocks.get(current_block_id)
                if not block:
                    break
                
                result = block.execute(context)
                results[current_block_id] = result
                
                if result.status == ExecutionStatus.FAILED:
                    self.status = ExecutionStatus.FAILED
                    break
                
                # Move to next block
                if block.next_blocks:
                    current_block_id = block.next_blocks[0]
                else:
                    current_block_id = None
            
            self.status = ExecutionStatus.COMPLETED
            
        except Exception as e:
            self.status = ExecutionStatus.FAILED
            return {"error": str(e)}
        
        return results
    
    def add_block(self, block: WorkflowBlock) -> None:
        """Add a block to the workflow"""
        self.blocks[block.id] = block
    
    def get_execution_summary(self, results: Dict[str, BlockResult]) -> Dict:
        """Get summary of workflow execution"""
        completed = sum(1 for r in results.values() if r.status == ExecutionStatus.COMPLETED)
        failed = sum(1 for r in results.values() if r.status == ExecutionStatus.FAILED)
        
        return {
            "workflow_id": self.id,
            "workflow_name": self.name,
            "status": self.status,
            "total_blocks": len(self.blocks),
            "completed_blocks": completed,
            "failed_blocks": failed,
            "execution_time": datetime.utcnow().isoformat()
        }


class WorkflowBuilder:
    """Builder class for constructing workflows"""
    
    def __init__(self, workflow_id: str, name: str, description: str = ""):
        self.workflow = Workflow(
            id=workflow_id,
            name=name,
            description=description
        )
        self.last_block_id = None
    
    def add_input(self, block_id: str, name: str, source: str = "", input_type: str = "manual") -> "WorkflowBuilder":
        """Add an input block"""
        block = InputBlock(
            id=block_id,
            type=BlockType.INPUT,
            name=name,
            config={"source": source, "type": input_type}
        )
        self._add_and_link(block)
        return self
    
    def add_ai_process(self, block_id: str, name: str, prompt: str, 
                      model: str = "gpt-3.5-turbo", input_source: str = "") -> "WorkflowBuilder":
        """Add an AI processing block"""
        block = AIProcessBlock(
            id=block_id,
            type=BlockType.AI_PROCESS,
            name=name,
            config={
                "prompt": prompt,
                "model": model,
                "input_source": input_source
            }
        )
        self._add_and_link(block)
        return self
    
    def add_decision(self, block_id: str, name: str, evaluate_block: str, 
                    expected_value: Any = True) -> "WorkflowBuilder":
        """Add a decision block"""
        block = DecisionBlock(
            id=block_id,
            type=BlockType.DECISION,
            name=name,
            config={
                "evaluate_block": evaluate_block,
                "expected_value": expected_value
            }
        )
        self._add_and_link(block)
        return self
    
    def add_output(self, block_id: str, name: str, destination: str = "", 
                  output_type: str = "manual") -> "WorkflowBuilder":
        """Add an output block"""
        block = OutputBlock(
            id=block_id,
            type=BlockType.OUTPUT,
            name=name,
            config={
                "destination": destination,
                "type": output_type,
                "source_block": self.last_block_id
            }
        )
        self._add_and_link(block)
        return self
    
    def _add_and_link(self, block: WorkflowBlock) -> None:
        """Add block and link from previous block"""
        self.workflow.add_block(block)
        
        if self.last_block_id:
            previous_block = self.workflow.blocks[self.last_block_id]
            if block.id not in previous_block.next_blocks:
                previous_block.next_blocks.append(block.id)
        else:
            # First block becomes start block
            self.workflow.start_block_id = block.id
        
        self.last_block_id = block.id
    
    def build(self) -> Workflow:
        """Build and return the workflow"""
        return self.workflow


# Factory function for creating workflows from templates
def create_workflow_from_template(template_name: str, config: Dict[str, Any]) -> Workflow:
    """Create a workflow from a predefined template"""
    
    templates = {
        "healthcare_clinical_docs": lambda c: WorkflowBuilder(
            f"{c.get('workflow_id', 'clinical_doc')}",
            "Clinical Documentation",
            "Automated clinical documentation and coding"
        ).add_input("clinical_notes", "Clinical Notes Input", input_type="manual")
         .add_ai_process("extract_diagnoses", "Extract Diagnoses", 
                        "Extract all diagnoses and conditions from the clinical notes.",
                        input_source="clinical_notes")
         .add_ai_process("code_procedures", "Code Procedures",
                        "Generate ICD-10 codes for diagnoses and CPT codes for procedures.",
                        model="gpt-4-turbo",
                        input_source="extract_diagnoses")
         .add_ai_process("generate_notes", "Generate Clinical Notes",
                        "Create standardized clinical documentation from extracted information.",
                        model="gpt-4-turbo",
                        input_source="code_procedures")
         .add_output("ehr_write", "Write to EHR", destination="ehr_system", output_type="api")
         .build(),
        
        "finance_reporting": lambda c: WorkflowBuilder(
            f"{c.get('workflow_id', 'finance_report')}",
            "Financial Report Automation",
            "Automated financial report generation"
        ).add_input("financial_data", "Financial Data Input", input_type="api")
         .add_ai_process("analyze_trends", "Analyze Trends",
                        "Analyze financial data and identify key trends and anomalies.",
                        input_source="financial_data")
         .add_ai_process("generate_insights", "Generate Insights",
                        "Generate strategic insights and recommendations based on trends.",
                        model="gpt-4-turbo",
                        input_source="analyze_trends")
         .add_ai_process("create_report", "Create Report",
                        "Generate comprehensive quarterly financial report with charts.",
                        model="gpt-4-turbo",
                        input_source="generate_insights")
         .add_output("report_output", "Save Report", destination="reports_db", output_type="database")
         .build(),
        
        "ecommerce_support": lambda c: WorkflowBuilder(
            f"{c.get('workflow_id', 'support_bot')}",
            "Customer Support Automation",
            "Automated customer support workflows"
        ).add_input("customer_inquiry", "Customer Inquiry", input_type="api")
         .add_ai_process("classify_inquiry", "Classify Inquiry",
                        "Classify the customer inquiry into categories: order, refund, inventory, other.",
                        input_source="customer_inquiry")
         .add_decision("check_type", "Check Type", evaluate_block="classify_inquiry", expected_value="order")
         .add_ai_process("process_order", "Process Order",
                        "Handle order-related inquiries with status checks and tracking.",
                        model="gpt-3.5-turbo",
                        input_source="customer_inquiry")
         .add_output("send_response", "Send Response", destination="notification", output_type="email")
         .build()
    }
    
    template_fn = templates.get(template_name)
    if not template_fn:
        raise ValueError(f"Unknown template: {template_name}")
    
    return template_fn(config)