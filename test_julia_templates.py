import subprocess
import os
from datetime import datetime
import glob
import json
from config.config import Config

class JuliaTemplateRunner:
    def __init__(self):
        """Initialize the Julia template runner"""
        self.julia_path = Config.JULIA_EXECUTABLE
        # Use absolute paths from the project root
        project_root = os.path.dirname(os.path.abspath(__file__))
        self.templates_dir = os.path.join(project_root, 'julia_templates')
        self.results_dir = os.path.join(project_root, 'simulation_results')
        
        # Create results directory if it doesn't exist
        os.makedirs(self.results_dir, exist_ok=True)
        
        if not os.path.exists(self.templates_dir):
            raise ValueError(f"Templates directory not found: {self.templates_dir}")
    
    def list_templates(self):
        """List all available Julia templates"""
        templates = glob.glob(os.path.join(self.templates_dir, '*.jl'))
        return [os.path.basename(t) for t in templates]
    
    def run_template(self, template_name, parameters=None):
        """Run a specific Julia template with optional parameters"""
        template_path = os.path.join(self.templates_dir, template_name)
        if not os.path.exists(template_path):
            raise ValueError(f"Template not found: {template_name}")
        
        # Create a unique directory for this run
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        run_dir = os.path.join(self.results_dir, f"run_{timestamp}_{template_name.replace('.jl', '')}")
        os.makedirs(run_dir, exist_ok=True)
        
        try:
            # Save parameters if provided
            if parameters:
                params_file = os.path.join(run_dir, 'parameters.json')
                with open(params_file, 'w') as f:
                    json.dump(parameters, f, indent=2)
            
            print(f"\nRunning template: {template_name}")
            print(f"Results will be saved in: {run_dir}")
            
            # Copy template to run directory
            with open(template_path, 'r') as src, \
                 open(os.path.join(run_dir, template_name), 'w') as dst:
                dst.write(src.read())
            
            # Run Julia script with full path
            script_path = os.path.join(run_dir, template_name)
            process = subprocess.Popen(
                [self.julia_path, script_path],
                cwd=run_dir,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            # Print output in real-time
            while True:
                output = process.stdout.readline()
                if output == '' and process.poll() is not None:
                    break
                if output:
                    print(output.strip())
            
            # Get any errors
            _, stderr = process.communicate()
            if process.returncode != 0:
                print(f"\nError running {template_name}:")
                print(stderr)
                return False
            
            # List generated files
            generated_files = os.listdir(run_dir)
            print("\nGenerated files:")
            for file in generated_files:
                print(f"- {file}")
            
            return True
            
        except Exception as e:
            print(f"\nError running template {template_name}: {str(e)}")
            return False

def run_all_templates():
    """Run all available Julia templates"""
    runner = JuliaTemplateRunner()
    templates = runner.list_templates()
    
    print(f"\nFound {len(templates)} Julia templates:")
    for i, template in enumerate(templates, 1):
        print(f"{i}. {template}")
    
    results = []
    for template in templates:
        print("\n" + "="*50)
        print(f"Testing template: {template}")
        print("="*50)
        
        success = runner.run_template(template)
        results.append((template, success))
    
    # Print summary
    print("\n" + "="*50)
    print("Test Results Summary")
    print("="*50)
    for template, success in results:
        status = "✅ Passed" if success else "❌ Failed"
        print(f"{status} - {template}")

def run_specific_template(template_name, parameters=None):
    """Run a specific template with optional parameters"""
    runner = JuliaTemplateRunner()
    if not template_name.endswith('.jl'):
        template_name += '.jl'
    
    if template_name not in runner.list_templates():
        print(f"Template not found: {template_name}")
        print("\nAvailable templates:")
        for template in runner.list_templates():
            print(f"- {template}")
        return False
    
    return runner.run_template(template_name, parameters)

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Run Julia simulation templates')
    parser.add_argument('--template', help='Specific template to run (optional)')
    parser.add_argument('--params', help='JSON string of parameters (optional)')
    
    args = parser.parse_args()
    
    if args.template:
        params = json.loads(args.params) if args.params else None
        run_specific_template(args.template, params)
    else:
        run_all_templates()