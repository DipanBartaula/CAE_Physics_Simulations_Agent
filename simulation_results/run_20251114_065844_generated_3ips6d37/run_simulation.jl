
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
println("
=== Setting Up Environment ===")
try
    println("Activating temporary environment...")
    Pkg.activate(temp=true)
    println("✓ Temporary environment activated")
catch e
    @error "Failed to activate temporary environment: ", e
    @warn "Falling back to default environment"
end

# Add package utilities
println("\n=== Loading Package Utilities ===")
try
    include(joinpath(raw"D:\physics_simulation_system_exception_feedback", "utils", "package_utils.jl"))
    using .PackageUtils
    println("✓ Package utilities loaded successfully")
catch e
    @error "✗ Failed to load package utilities: ", e
    @warn "Package management features will be limited"
end

# Try to detect and install required packages
if @isdefined(PackageUtils)
    try
        println("
=== Detecting Required Packages ===")
        required_pkgs = PackageUtils.detect_required_packages("D:\physics_simulation_system_exception_feedback\simulation_results\run_20251114_065844_generated_3ips6d37\generated_3ips6d37.jl")
        println("Required packages: ", required_pkgs)

        # Track installation status
        success_count = 0
        fail_count = 0

        # Install and load each package
        for pkg in required_pkgs
            println("
[Package: ", pkg, "]")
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
        println("
=== Package Installation Summary ===")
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
println("
=== Starting Simulation ===
")
try
    include("D:\physics_simulation_system_exception_feedback\simulation_results\run_20251114_065844_generated_3ips6d37\generated_3ips6d37.jl")
    println("
=== Simulation Completed Successfully ===")
catch e
    @error "✗ Error running simulation: ", e
    rethrow()
end
