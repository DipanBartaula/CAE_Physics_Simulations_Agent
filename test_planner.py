import sys
from agents.simulation_planner import SimulationPlanner

def main():
    if len(sys.argv) < 2:
        print("Usage: python run_planner.py \"Your simulation request\"")
        return
    
    user_request = " ".join(sys.argv[1:])
    planner = SimulationPlanner()
    
    print("\nGenerating simulation plan...\n")
    plan = planner.plan_simulation(user_request)
    
    print("\n=== Simulation Plan ===")
    print(plan)

if __name__ == "__main__":
    main()