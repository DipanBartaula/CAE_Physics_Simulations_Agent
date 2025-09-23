import autogen
from config.agents_config import get_llm_config, CODE_GENERATOR_PROMPT
import os
import tempfile

class CodeGenerator:
    def __init__(self):
        self.llm_config = get_llm_config()
        self.agent = autogen.AssistantAgent(
            name="CodeGenerator",
            system_message=CODE_GENERATOR_PROMPT,
            llm_config=self.llm_config,
        )
    
    def generate_julia_code(self, simulation_plan, user_requirements):
        """Generate Julia code based on simulation plan"""
        code_prompt = f"""
        Simulation Plan: {simulation_plan}
        User Requirements: {user_requirements}
        
        Generate complete Julia code that:
        1. Implements the physics simulation
        2. Includes all necessary package imports
        3. Has proper error handling and logging
        4. Saves results to files (CSV, PNG plots)
        5. Includes progress indicators for long simulations
        6. Is optimized for performance
        
        Provide the complete .jl file content.
        """
        
        user_proxy = autogen.UserProxyAgent(
            name="temp_user",
            human_input_mode="NEVER",
            code_execution_config=False
        )
        
        user_proxy.initiate_chat(
            self.agent,
            message=code_prompt,
            max_turns=1
        )
        
        julia_code = self.agent.last_message()["content"]
        
        # Save generated code to temporary file
        return self._save_code_to_file(julia_code)
    
    def _save_code_to_file(self, code):
        """Save Julia code to temporary file"""
        # Extract code from markdown if present
        if "```julia" in code:
            code = code.split("```julia")[1].split("```")[0].strip()
        elif "```" in code:
            code = code.split("```")[1].split("```")[0].strip()
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.jl', delete=False) as f:
            f.write(code)
            return f.name
