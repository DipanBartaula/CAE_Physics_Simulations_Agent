import autogen
from autogen import AssistantAgent, UserProxyAgent
from config.agents_config import get_llm_config, SIMULATION_PLANNER_PROMPT
import json
import re   
import logging
logger = logging.getLogger(__name__)

class SimulationPlanner:
    def __init__(self):
        self.llm_config = get_llm_config()
        self.agent = AssistantAgent(
            name="SimulationPlanner",
            system_message=SIMULATION_PLANNER_PROMPT,
            llm_config=self.llm_config,
        )
    
    def plan_simulation(self, user_request):
        """Plan a physics simulation based on user request"""
        planning_prompt = f"""
                            User Request: {user_request}

                            Please provide a structured simulation plan in JSON only. The JSON object MUST include these keys:
                            - "simulation_type": string
                            - "julia_packages": array of strings
                            - "parameters": object of parameter names to values
                            - "expected_time": string (e.g. "5m", "2h")
                            - "output_format": string (e.g. "csv", "png", "zip")
                            - "visualizations": array of strings (plots to produce)
                            - "challenges": array of strings
                            - "notes": string

                            Return ONLY the JSON object (no explanatory text).
                            """
        
        # Create a temporary user proxy for interaction
        user_proxy = UserProxyAgent(
            name="temp_user",
            human_input_mode="NEVER",
            code_execution_config=False
        )
        
        # Initiate chat to get plan
        user_proxy.initiate_chat(
            self.agent,
            message=planning_prompt,
            max_turns=1
        )




        content = self.agent.last_message().get("content") if isinstance(self.agent.last_message(), dict) else self.agent.last_message()
        # If agent returned a dict already, return it
        if isinstance(content, dict):
            return content

        # Try to extract/parse JSON
        parsed = None
        if isinstance(content, str):
            parsed = self._extract_json(content)
        
        if parsed is not None:
            # Ensure it is a dict; if list, wrap
            if isinstance(parsed, list):
                return {"visualizations": parsed}
            if isinstance(parsed, dict):
                return parsed

        # Fallback: return raw string under a key so callers expecting dict won't fail
        logger.debug("Planner returned non-JSON content, returning raw string in 'notes'")
        return {
            "simulation_type": "unknown",
            "julia_packages": [],
            "parameters": {},
            "expected_time": "unknown",
            "output_format": "unknown",
            "visualizations": [],
            "challenges": [],
            "notes": content if isinstance(content, str) else str(content)
        }
        print(content)
        return content


    def _extract_json(self, text):
            # try direct parse, then try to find a JSON substring
            try:
                return json.loads(text)
            except Exception:
                pass
            m = re.search(r'(\{[\s\S]*\})', text)
            if m:
                try:
                    return json.loads(m.group(1))
                except Exception:
                    pass
            m = re.search(r'(\[[\s\S]*\])', text)
            if m:
                try:
                    return json.loads(m.group(1))
                except Exception:
                    pass
            return None



        