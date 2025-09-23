# Basic Physics Simulation Template
using DifferentialEquations
using Plots
using CSV
using DataFrames

println("Starting physics simulation...")

# Example: Simple Harmonic Oscillator
function harmonic_oscillator!(du, u, p, t)
    ω = p[1]  # angular frequency
    du[1] = u[2]      # dx/dt = v
    du[2] = -ω^2 * u[1]  # dv/dt = -ω²x
end

# Parameters
ω = 2π  # frequency = 1 Hz
p = [ω]

# Initial conditions [position, velocity]
u0 = [1.0, 0.0]

# Time span
tspan = (0.0, 2.0)

# Solve ODE
println("Solving differential equation...")
prob = ODEProblem(harmonic_oscillator!, u0, tspan, p)
sol = solve(prob, Tsit5(), reltol=1e-8, abstol=1e-8)

# Create plots
println("Creating visualizations...")
plot_x = plot(sol.t, sol[1,:], label="Position", xlabel="Time (s)", ylabel="Position (m)")
plot_v = plot(sol.t, sol[2,:], label="Velocity", xlabel="Time (s)", ylabel="Velocity (m/s)")
plot_phase = plot(sol[1,:], sol[2,:], label="Phase Space", xlabel="Position (m)", ylabel="Velocity (m/s)")

# Save plots
savefig(plot_x, "position_vs_time.png")
savefig(plot_v, "velocity_vs_time.png")
savefig(plot_phase, "phase_space.png")

# Save data to CSV
println("Saving data...")
df = DataFrame(time=sol.t, position=sol[1,:], velocity=sol[2,:])
CSV.write("simulation_data.csv", df)

println("Simulation completed successfully!")
println("Generated files:")
println("- position_vs_time.png")
println("- velocity_vs_time.png")
println("- phase_space.png")
println("- simulation_data.csv")