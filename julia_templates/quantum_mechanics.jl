# julia_templates/quantum_mechanics.jl  
using DifferentialEquations
using LinearAlgebra
using Plots
using FFTW
using SpecialFunctions
using SparseArrays
using Zygote


println("Starting Quantum Mechanics Simulation...")

# Time-dependent Schrödinger equation solver
function schrodinger_1d(x, psi0, V, dt, nsteps; hbar=1.0, m=1.0)
    dx = x[2] - x[1]
    nx = length(x)
    
    # Kinetic energy operator (finite difference)
    T = zeros(ComplexF64, nx, nx)
    for i in 2:nx-1
        T[i,i-1] = 1.0
        T[i,i] = -2.0  
        T[i,i+1] = 1.0
    end
    T *= -hbar^2/(2*m*dx^2)
    
    # Potential energy operator
    V_op = Diagonal(V)
    
    # Hamiltonian
    H = T + V_op
    
    # Time evolution operator
    U = exp(-1im * H * dt / hbar)
    
    # Storage for wave function evolution
    psi_t = zeros(ComplexF64, nx, nsteps+1)
    psi_t[:, 1] = psi0
    
    println("Evolving quantum wave function...")
    psi = copy(psi0)
    
    for step in 1:nsteps
        if step % 100 == 0
            println("Step $step/$nsteps")
        end
        
        psi = U * psi
        
        # Normalize
        psi /= sqrt(sum(abs2.(psi)) * dx)
        
        psi_t[:, step+1] = psi
    end
    
    return psi_t
end

# Setup quantum system - particle in double well
nx = 512
L = 20.0
x = range(-L/2, L/2, length=nx)
dx = x[2] - x[1]

# Double well potential
a = 2.0  # well separation
V0 = 10.0  # barrier height
w = 0.5   # well width

V = V0 * exp.(-((x .+ a/2).^2)/(2*w^2)) .+ V0 * exp.(-((x .- a/2).^2)/(2*w^2))
V = V0 .- V  # Invert to make wells

# Initial wave packet (Gaussian)
x0 = -3.0  # initial position
p0 = 2.0   # initial momentum
sigma = 0.5  # width

psi0 = exp.(1im * p0 * x) .* exp.(-((x .- x0).^2)/(4*sigma^2))
psi0 = psi0 / sqrt(sum(abs2.(psi0)) * dx)  # normalize

# Time parameters
dt = 0.01
T = 10.0
nsteps = Int(T/dt)

# Solve Schrödinger equation
psi_evolution = schrodinger_1d(x, psi0, V, dt, nsteps)

println("Creating quantum visualizations...")

# Plot potential and initial wave function
plot(x, V, label="Potential", linewidth=2)
plot!(x, 5*abs2.(psi0), label="|ψ₀|²", linewidth=2)
xlabel!("Position")
ylabel!("Energy / Probability Density")  
title!("Initial State and Potential")
savefig("initial_state.png")

# Animate wave function evolution (show final frame)
plot(x, V/max(V...), label="Potential (normalized)", alpha=0.5)
plot!(x, abs2.(psi_evolution[:, end]), label="|ψ(T)|²", linewidth=2)
plot!(x, real(psi_evolution[:, end]), label="Re[ψ(T)]", linewidth=2)
xlabel!("Position")
ylabel!("Wave Function")
title!("Final Wave Function")
savefig("final_wavefunction.png")

# Probability density evolution (2D plot)
t_points = range(0, T, length=nsteps+1)
prob_density = abs2.(psi_evolution)

heatmap(t_points, x, prob_density, 
        xlabel="Time", ylabel="Position", 
        title="Probability Density Evolution")
savefig("probability_evolution.png")

# Calculate expectation values
x_exp = zeros(nsteps+1)
p_exp = zeros(ComplexF64, nsteps+1)

for i in 1:nsteps+1
    psi = psi_evolution[:, i]
    
    # Position expectation value
    x_exp[i] = real(sum(conj.(psi) .* x .* psi) * dx)
    
    # Momentum expectation value (using derivative)
    psi_deriv = finite_diff_gradient(psi, dx)
    p_exp[i] = -1im * sum(conj.(psi) .* psi_deriv) * dx
end

plot(t_points, x_exp, label="⟨x⟩", linewidth=2)
xlabel!("Time")
ylabel!("Position")
title!("Position Expectation Value")
savefig("position_expectation.png")

plot(t_points, real(p_exp), label="⟨p⟩", linewidth=2)
xlabel!("Time") 
ylabel!("Momentum")
title!("Momentum Expectation Value")
savefig("momentum_expectation.png")

println("Quantum mechanics simulation completed!")
println("Generated files:")
println("- initial_state.png")
println("- final_wavefunction.png") 
println("- probability_evolution.png")
println("- position_expectation.png")
println("- momentum_expectation.png")

function finite_diff_gradient(f::AbstractVector, dx::Real)
    n = length(f)
    grad = similar(f)
    if n >= 2
        grad[1] = (f[2] - f[1]) / dx
        for i in 2:n-1
            grad[i] = (f[i+1] - f[i-1]) / (2dx)
        end
        grad[n] = (f[n] - f[n-1]) / dx
    else
        grad[1] = zero(eltype(f))
    end
    return grad