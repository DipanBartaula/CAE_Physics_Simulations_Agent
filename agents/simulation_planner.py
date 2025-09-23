import autogen
from config.agents_config import get_llm_config, SIMULATION_PLANNER_PROMPT

class SimulationPlanner:
    def __init__(self):
        self.llm_config = get_llm_config()
        self.agent = autogen.AssistantAgent(
            name="SimulationPlanner",
            system_message=SIMULATION_PLANNER_PROMPT,
            llm_config=self.llm_config,
        )
    
    def plan_simulation(self, user_request):
        """Plan a physics simulation based on user request"""
        planning_prompt = f"""
        User Request: {user_request}
        
        Please provide a detailed simulation plan including:
        1. Simulation type and physics domain
        2. Required Julia packages
        3. Key parameters and initial conditions
        4. Expected computation time and resources
        5. Output format and visualizations
        6. Potential challenges and solutions
        
        Format your response as a structured plan.
        """
        
        # Create a temporary user proxy for interaction
        user_proxy = autogen.UserProxyAgent(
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
        
        return self.agent.last_message()["content"]