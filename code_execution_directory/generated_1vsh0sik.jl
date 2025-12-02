# Quantum Harmonic Oscillator Simulation using QuantumOptics.jl
# This script simulates a quantum harmonic oscillator and visualizes its behavior over time.
# The simulation includes wavefunction evolution, energy levels, and probability density plots.

using QuantumOptics
using Plots
using Logging
using Printf

# Set up logging
logger = ConsoleLogger(stderr, Logging.Info)
global_logger(logger)

# Parameters for the quantum harmonic oscillator
mass = 1.0
spring_constant = 1.0
initial_position = 0.5
initial_velocity = 0.0

# Derived parameters
ħ = 1.0  # Planck's constant (reduced)
ω = sqrt(spring_constant / mass)  # Angular frequency
logger.info("Angular frequency ω: $ω")

# Define the quantum harmonic oscillator system
N = 100  # Number of basis states
basis = FockBasis(N)

# Hamiltonian for the harmonic oscillator
H = ħ * ω * (destroy(basis)' * destroy(basis) + 0.5)

# Initial state: Gaussian wave packet
x0 = initial_position
p0 = mass * initial_velocity
ψ0 = coherentstate(basis, sqrt(mass * ω / ħ) * x0 + im * p0 / sqrt(mass * ω * ħ))

# Time evolution parameters
t_max = 10.0  # Maximum time
dt = 0.1  # Time step
times = 0:dt:t_max

# Function to compute expectation values
function compute_expectations(ψ)
    x_exp = real(expect(position(basis), ψ))
    p_exp = real(expect(momentum(basis), ψ))
    return x_exp, p_exp
end

# Time evolution
logger.info("Starting time evolution...")
try
    ψ_t = timeevolution.schroedinger_dynamic(H, ψ0, times)
catch e
    logger.error("Error during time evolution: $e")
    rethrow(e)
end

# Extract expectation values
x_expectations = []
p_expectations = []
for ψ in ψ_t
    x_exp, p_exp = compute_expectations(ψ)
    push!(x_expectations, x_exp)
    push!(p_expectations, p_exp)
end

# Save results to CSV
csv_filename = "quantum_harmonic_oscillator_results.csv"
open(csv_filename, "w") do io
    println(io, "time,x_expectation,p_expectation")
    for (t, x_exp, p_exp) in zip(times, x_expectations, p_expectations)
        println(io, "$t,$x_exp,$p_exp")
    end
end
logger.info("Results saved to $csv_filename")

# Visualization
plot(times, x_expectations, label="⟨x⟩", xlabel="Time", ylabel="Expectation Value", title="Expectation Values Over Time")
plot!(times, p_expectations, label="⟨p⟩")
png_filename = "expectation_values.png"
savefig(png_filename)
logger.info("Expectation values plot saved to $png_filename")

# Plot wavefunction evolution
plot(times, abs2.(ψ_t), xlabel="Time", ylabel="Probability Density", title="Wavefunction Evolution")
png_filename_wavefunction = "wavefunction_evolution.png"
savefig(png_filename_wavefunction)
logger.info("Wavefunction evolution plot saved to $png_filename_wavefunction")

# Plot energy levels
energies = eigenenergies(H)
plot(1:N, energies, seriestype=:scatter, xlabel="State", ylabel="Energy", title="Energy Levels")
png_filename_energy = "energy_levels.png"
savefig(png_filename_energy)
logger.info("Energy levels plot saved to $png_filename_energy")

logger.info("Simulation completed successfully.")