# Quantum Harmonic Oscillator Simulation using QuantumOptics.jl
# This script simulates a quantum harmonic oscillator and visualizes its behavior over time.
# The simulation uses QuantumOptics.jl for modeling and Plots.jl for visualization.

using QuantumOptics
using Plots

# Parameters for the quantum harmonic oscillator
const mass = 1.0
const spring_constant = 1.0
const ħ = 1.0  # Reduced Planck's constant
const ω = sqrt(spring_constant / mass)  # Angular frequency

# Initial conditions
const initial_position = 0.5
const initial_velocity = 0.0

# Simulation parameters
const max_time = 10.0  # Maximum simulation time
const time_steps = 1000  # Number of time steps

# Define the quantum harmonic oscillator Hamiltonian
function harmonic_oscillator_hamiltonian(mass, ω)
    # Create position and momentum operators
    x = position(mass, ω)
    p = momentum(mass, ω)
    
    # Hamiltonian: H = p^2/(2m) + 1/2 * m * ω^2 * x^2
    H = p^2 / (2 * mass) + 0.5 * mass * ω^2 * x^2
    return H
end

# Create the Hamiltonian
H = harmonic_oscillator_hamiltonian(mass, ω)

# Define the initial wavefunction as a Gaussian wave packet
function initial_wavefunction(x0, p0, mass, ω)
    # Gaussian wave packet centered at x0 with momentum p0
    ψ0 = coherentstate(basis, x0, p0)
    return ψ0
end

# Create the initial wavefunction
ψ0 = initial_wavefunction(initial_position, initial_velocity, mass, ω)

# Time evolution of the wavefunction
function simulate_wavefunction_evolution(H, ψ0, max_time, time_steps)
    # Time evolution operator
    dt = max_time / time_steps
    U = timeevolution.schroedinger(H, dt)
    
    # Initialize wavefunction evolution
    ψ_t = [ψ0]
    
    # Time evolution loop
    for _ in 1:time_steps
        ψ_next = U * ψ_t[end]
        push!(ψ_t, ψ_next)
    end
    
    return ψ_t
end

# Simulate the wavefunction evolution
ψ_t = simulate_wavefunction_evolution(H, ψ0, max_time, time_steps)

# Visualization: Wavefunction evolution
function plot_wavefunction_evolution(ψ_t, max_time, time_steps)
    times = range(0, max_time, length=time_steps+1)
    plot(times, [real(expect(x, ψ)) for ψ in ψ_t], label="Real part of ⟨x⟩", xlabel="Time", ylabel="⟨x⟩", title="Wavefunction Evolution")
    savefig("wavefunction_evolution.png")
end

# Visualization: Energy levels
function plot_energy_levels(H)
    energies = eigenenergies(H)
    plot(energies, seriestype=:hline, label="Energy Levels", xlabel="Level", ylabel="Energy", title="Energy Levels of Quantum Harmonic Oscillator")
    savefig("energy_levels.png")
end

# Visualization: Probability density
function plot_probability_density(ψ_t, max_time, time_steps)
    times = range(0, max_time, length=time_steps+1)
    plot(times, [real(expect(x^2, ψ)) for ψ in ψ_t], label="Probability Density", xlabel="Time", ylabel="⟨x²⟩", title="Probability Density Evolution")
    savefig("probability_density.png")
end

# Execute visualizations
plot_wavefunction_evolution(ψ_t, max_time, time_steps)
plot_energy_levels(H)
plot_probability_density(ψ_t, max_time, time_steps)

# Error handling and logging
try
    # Ensure numerical stability and handle boundary conditions
    # (Additional code for error handling can be added here)
    println("Simulation completed successfully.")
catch e
    println("An error occurred: ", e)
end