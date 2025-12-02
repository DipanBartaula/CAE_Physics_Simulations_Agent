# utils/package_utils.jl
module PackageUtils

using Pkg

function ensure_package(package_name::String)
    try
        # Try to load the package
        @eval using $(Symbol(package_name))
        @info "Package already installed: $package_name"
    catch e
        if isa(e, ArgumentError) || isa(e, LoadError)
            # If package is not found, install it
            @info "Installing package: $package_name"
            Pkg.add(package_name)
            
            # Try loading again
            @eval using $(Symbol(package_name))
            @info "Successfully installed and loaded $package_name"
        else
            # Re-throw other errors
            rethrow(e)
        end
    end
    return nothing
end

function detect_required_packages(julia_file::String)
    required_packages = String[]
    
    # Common Julia packages to check for
    common_packages = [
        "DifferentialEquations", "Plots", "CSV", "DataFrames", 
        "LinearAlgebra", "SparseArrays", "PyPlot", "GR", "Distributions",
        "Statistics", "Random", "FFTW", "SpecialFunctions", "Optim"
    ]
    
    try
        # Read the file
        content = read(julia_file, String)
        
        # Check for using/import statements
        for line in split(content, '\n')
            line = strip(line)
            (startswith(line, "using ") || startswith(line, "import ")) || continue
            
            # Extract package name
            pkg = split(line)[2]
            pkg = replace(pkg, r"\..*" => "")  # Handle using Package.SubModule
            pkg = replace(pkg, r"[:;]" => "")  # Remove any trailing symbols
            
            push!(required_packages, pkg)
        end
        
        # Add common packages if they're used but not explicitly imported
        for pkg in common_packages
            if occursin(pkg, content) && !(pkg in required_packages)
                push!(required_packages, pkg)
            end
        end
    catch e
        @warn "Error detecting packages: $e"
    end
    
    return unique(required_packages)
end

end # module