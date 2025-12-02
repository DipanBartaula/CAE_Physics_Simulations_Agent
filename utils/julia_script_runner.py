import os
import subprocess
import json
from datetime import datetime
from pathlib import Path
from config.config import Config

class JuliaScriptRunner:
    def __init__(self):
        """Initialize the Julia script runner with paths from config"""
        self.julia_path = Config.JULIA_EXECUTABLE
        self.project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.results_dir = os.path.join(self.project_root, 'simulation_results')
        
        # Create results directory if it doesn't exist
        os.makedirs(self.results_dir, exist_ok=True)
    
    def _create_run_directory(self, script_name):
        """Create a timestamped run directory for the script"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        script_base = os.path.splitext(os.path.basename(script_name))[0]
        run_dir = os.path.join(self.results_dir, f"run_{timestamp}_{script_base}")
        os.makedirs(run_dir, exist_ok=True)
        return run_dir
    
    def _create_wrapper_script(self, script_path, run_dir):
        """Create a wrapper script that handles package installation"""
        print(f"[JuliaRunner] _create_wrapper_script called")
        print(f"[JuliaRunner]   script_path: {script_path}")
        print(f"[JuliaRunner]   run_dir: {run_dir}")

        # Convert Windows paths to use forward slashes for Julia compatibility
        def normalize_path(path):
            return str(Path(path).resolve()).replace('\\\\', '/')

        try:
            project_root = normalize_path(self.project_root)
            script_path_norm = normalize_path(script_path)

            print(f"[JuliaRunner]   Normalized project_root: {project_root}")
            print(f"[JuliaRunner]   Normalized script_path: {script_path_norm}")

            wrapper_script = f"""
# Auto-generated wrapper script
using Pkg
using Logging

# Set up logging
logger = ConsoleLogger(stderr, Logging.Info)

# Function to handle package operations with proper logging
function install_package(pkg)
    println("Installing package: ", pkg)
    try
        Pkg.add(pkg)
        println("✓ Successfully installed ", pkg)
        return true
    catch e
        @error "✗ Failed to install ", pkg, ": ", e
        return false
    end
end

# Activate a temporary environment
println("\n=== Setting Up Environment ===")
try
    println("Activating temporary environment...")
    Pkg.activate(temp=true)
    println("✓ Temporary environment activated")
catch e
    @error "Failed to activate temporary environment: ", e
    @warn "Falling back to default environment"
end

# Add package utilities
println("\\n=== Loading Package Utilities ===")
try
    include(joinpath(raw"{project_root}", "utils", "package_utils.jl"))
    using .PackageUtils
    println("✓ Package utilities loaded successfully")
catch e
    @error "✗ Failed to load package utilities: ", e
    @warn "Package management features will be limited"
end

# Try to detect and install required packages
if @isdefined(PackageUtils)
    try
        println("\n=== Detecting Required Packages ===")
        required_pkgs = PackageUtils.detect_required_packages("{script_path_norm}")
        println("Required packages: ", required_pkgs)

        # Track installation status
        success_count = 0
        fail_count = 0

        # Install and load each package
        for pkg in required_pkgs
            println("\n[Package: ", pkg, "]")
            try
                if PackageUtils.ensure_package(pkg)
                    println("✓ Package already installed: ", pkg)
                    success_count += 1
                else
                    if install_package(pkg)
                        success_count += 1
                    else
                        fail_count += 1
                    end
                end
            catch e
                @error "✗ Error processing package ", pkg, ": ", e
                fail_count += 1
            end
        end

        # Print summary
        println("\n=== Package Installation Summary ===")
        println("Successfully installed/verified: ", success_count, " packages")
        if fail_count > 0
            @warn "Failed to install/verify: ", fail_count, " packages"
        end

    catch e
        @error "✗ Error during package detection/installation: ", e
        @warn "Continuing with execution - some functionality may be limited"
    end
end

# Now run the original script
println("\n=== Starting Simulation ===\n")
try
    include("{script_path_norm}")
    println("\n=== Simulation Completed Successfully ===")
catch e
    @error "✗ Error running simulation: ", e
    rethrow()
end
"""
            print("[JuliaRunner]   Wrapper script generated in memory")

            wrapper_path = os.path.join(run_dir, "run_simulation.jl")
            print(f"[JuliaRunner]   Writing wrapper script to: {wrapper_path}")

            # Ensure run_dir exists before writing
            os.makedirs(run_dir, exist_ok=True)

            with open(wrapper_path, 'w', encoding='utf-8') as f:
                f.write(wrapper_script)

            if not os.path.exists(wrapper_path):
                raise RuntimeError(f"Wrapper script was not created at: {wrapper_path}")

            print(f"[JuliaRunner]   Wrapper script successfully written: {wrapper_path}")
            return wrapper_path

        except Exception as e:
            import traceback
            print("[JuliaRunner] ERROR in _create_wrapper_script:", str(e))
            traceback.print_exc()
            # Re-raise so that run_script can handle/propagate it
            raise

    def run_script(self, script_path, parameters=None):
        """
        Run a Julia script with the same pattern as test_julia_templates.py
        
        Args:
            script_path (str): Path to the Julia script to run
            parameters (dict, optional): Parameters to pass to the script
            
        Returns:
            dict: Result of the execution with status and output
        """
        try:
            print("[JuliaRunner] run_script called")
            print(f"[JuliaRunner]   script_path argument: {script_path}")
            print(f"[JuliaRunner]   parameters argument: {parameters}")

            # Create run directory
            run_dir = self._create_run_directory(script_path)
            print(f"[JuliaRunner] Created run directory: {run_dir}")

            # Save parameters if provided
            if parameters:
                params_file = os.path.join(run_dir, 'parameters.json')
                print(f"[JuliaRunner] Writing parameters to: {params_file}")
                with open(params_file, 'w') as f:
                    json.dump(parameters, f, indent=2)
            else:
                print("[JuliaRunner] No parameters provided")

            print(f"[JuliaRunner] Preparing to execute script: {script_path}")
            print(f"[JuliaRunner] Run directory: {run_dir}")
            
            # Ensure the script exists
            if not os.path.exists(script_path):
                print(f"[JuliaRunner] ERROR: Script file does not exist: {script_path}")
                raise FileNotFoundError(f"Script file not found: {script_path}")
                
            # Copy script to run directory
            script_name = os.path.basename(script_path)
            dest_script_path = os.path.join(run_dir, script_name)
            
            print(f"[JuliaRunner] Copying script to: {dest_script_path}")
            with open(script_path, 'r') as src:
                script_content = src.read()
                with open(dest_script_path, 'w') as dst:
                    dst.write(script_content)
            
            print("[JuliaRunner] Creating wrapper script...")
            wrapper_path = self._create_wrapper_script(dest_script_path, run_dir)
            
            if not os.path.exists(wrapper_path):
                raise RuntimeError(f"Failed to create wrapper script at: {wrapper_path}")
                
            print(f"[JuliaRunner] Wrapper script created at: {wrapper_path}")
            
            # Build the Julia command
            julia_cmd = [self.julia_path, '--project=@.', wrapper_path]
            print(f"[JuliaRunner] Julia executable path: {self.julia_path}")
            print(f"[JuliaRunner] Executing: {' '.join(julia_cmd)}")
            
            # Run the wrapper script
            print("[JuliaRunner] Starting Julia process via subprocess.Popen...")
            process = subprocess.Popen(
                julia_cmd,
                cwd=run_dir,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1,  # Line buffered
                universal_newlines=True
            )
            print(f"[JuliaRunner] Julia process started with PID: {process.pid}")
            
            # Capture output
            stdout_lines = []
            stderr_lines = []
            
            print("[JuliaRunner] Starting to capture output...")
            
            def read_stream(stream, output_list, prefix=''):
                while True:
                    line = stream.readline()
                    if not line and process.poll() is not None:
                        break
                    if line:
                        line = line.strip()
                        output_list.append(line)
                        print(f"{prefix}{line}")
            
            # Start threads to read stdout and stderr
            import threading
            stdout_thread = threading.Thread(
                target=read_stream, 
                args=(process.stdout, stdout_lines)
            )
            stderr_thread = threading.Thread(
                target=read_stream, 
                args=(process.stderr, stderr_lines, 'ERROR: ')
            )
            
            stdout_thread.start()
            stderr_thread.start()

            print("[JuliaRunner] Waiting for Julia process to complete...")
            # Wait for process to complete
            return_code = process.wait()
            
            # Wait for output threads to finish
            stdout_thread.join(timeout=5)
            stderr_thread.join(timeout=5)
            
            # Get any remaining output
            print("[JuliaRunner] Collecting any remaining output from process.communicate()...")
            remaining_stdout, remaining_stderr = process.communicate()
            if remaining_stdout:
                stdout_lines.extend(remaining_stdout.strip().split('\n'))
            if remaining_stderr:
                stderr_lines.extend(remaining_stderr.strip().split('\n'))
            
            print(f"[JuliaRunner] Process completed with return code: {return_code}")
            
            # Prepare result
            result = {
                'success': process.returncode == 0,
                'return_code': process.returncode,
                'stdout': '\n'.join(stdout_lines),
                'stderr': '\n'.join(stderr_lines),
                'run_directory': run_dir,
                'output_files': os.listdir(run_dir) if os.path.exists(run_dir) else []
            }
            
            return result

        except Exception as e:
            import traceback
            print("[JuliaRunner] ERROR in run_script:", str(e))
            traceback.print_exc()
            return {
                'success': False,
                'error': str(e),
                'return_code': -1,
                'run_directory': run_dir if 'run_dir' in locals() else None
            }
