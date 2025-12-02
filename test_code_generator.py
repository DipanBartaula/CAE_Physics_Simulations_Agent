import os
import tempfile
from agents.code_generator import CodeGenerator

def test_code_generator():
    print("Testing CodeGenerator...")
    
    # Initialize the code generator
    code_gen = CodeGenerator()
    
    # Test case 1: Basic code generation
    print("\nTest 1: Basic code generation")
    simulation_plan = """
    Simulate a simple harmonic oscillator with:
    - Mass: 1.0 kg
    - Spring constant: 1.0 N/m
    - Initial displacement: 1.0 m
    - Time span: 0 to 10 seconds
    """
    
    requirements = """
    - Use DifferentialEquations.jl for the solver
    - Create plots using Plots.jl
    - Save results to CSV
    - Include error handling
    """
    
    print("Generating code...")
    try:
        # Generate the Julia code
        output_file = code_gen.generate_julia_code(simulation_plan, requirements)
        print(f"Generated file: {output_file}")
        
        # Verify the file was created
        if os.path.exists(output_file):
            print("✅ Test 1 passed: File created successfully")
            print("File content preview:")
            with open(output_file, 'r') as f:
                print(f"--- Start of file ---\n{f.read(200)}...\n--- End of preview ---")
            
            # Clean up
            os.unlink(output_file)
        else:
            print("❌ Test 1 failed: File was not created")
            
    except Exception as e:
        print(f"❌ Test 1 failed with error: {str(e)}")
    
    # Test case 2: Empty inputs
    print("\nTest 2: Empty inputs")
    try:
        output_file = code_gen.generate_julia_code("", "")
        if os.path.exists(output_file):
            print(f"✅ Test 2 passed but unexpected file was created: {output_file}")
            os.unlink(output_file)
    except Exception as e:
        print(f"✅ Test 2 passed (expected error with empty inputs): {str(e)}")
    
    # Test case 3: Code extraction from markdown
    print("\nTest 3: Code extraction from markdown")
    test_code = """
    Some text before
    ```julia
    println("Hello, World!")
    ```
    Some text after
    """
    
    temp_file = None
    try:
        temp_file = code_gen._save_code_to_file(test_code)
        print(f"Temporary file created: {temp_file}")
        
        with open(temp_file, 'r') as f:
            content = f.read().strip()
            if content == 'println("Hello, World!")':
                print("✅ Test 3 passed: Code extracted correctly from markdown")
            else:
                print(f"❌ Test 3 failed: Unexpected content: {content}")
                
    except Exception as e:
        print(f"❌ Test 3 failed with error: {str(e)}")
    finally:
        if temp_file and os.path.exists(temp_file):
            os.unlink(temp_file)
    
    print("\nTest completed!")

if __name__ == "__main__":
    test_code_generator()
