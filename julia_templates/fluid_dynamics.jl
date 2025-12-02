# julia_templates/fluid_dynamics.jl
using DifferentialEquations
using Plots
using LinearAlgebra
using SparseArrays

# Enable GR backend with video output support
ENV["GKSwstype"] = "100"
pyplot()  # Use PyPlot backend for better animation support

println("Starting 2D Fluid Dynamics Simulation...")

# Navier-Stokes solver for 2D incompressible flow
function navier_stokes_2d(nx, ny, Re, dt, nsteps)
    # Grid setup
    dx, dy = 1.0/(nx-1), 1.0/(ny-1)
    x = [i*dx for i in 0:nx-1]
    y = [j*dy for j in 0:ny-1]
    
    # Initialize velocity and pressure fields
    u = zeros(nx, ny)  # x-velocity
    v = zeros(nx, ny)  # y-velocity  
    p = zeros(nx, ny)  # pressure
    
    # Boundary conditions (lid-driven cavity)
    u[end, :] .= 1.0  # Moving lid
    
    println("Running fluid simulation for $nsteps steps...")
    
    for step in 1:nsteps
        if step % 100 == 0
            println("Step $step/$nsteps")
        end
        
        # Solve momentum equations (simplified)
        u_new, v_new = update_velocity(u, v, p, dx, dy, dt, Re)
        
        # Solve pressure correction
        p = solve_pressure(u_new, v_new, dx, dy, dt)
        
        u, v = u_new, v_new
        
        # Apply boundary conditions
        apply_boundary_conditions!(u, v)
        
        # Create animation frame
        if step % 10 == 0  # Save every 10th step
            plt = heatmap(x, y, u',
                         title="Fluid Flow Velocity (Step $step)",
                         xlabel="x", ylabel="y",
                         color=:viridis,
                         clims=(-1, 1))
            frame(anim)
        end
    end
    
    # Save the animation as MP4
    animation_path = "simulation_animation.mp4"
    println("Saving animation to: $(abspath(animation_path))")
    mp4(anim, animation_path, fps=30)
    println("Animation saved successfully!")
    
    return u, v, p, x, y
end

function update_velocity(u, v, p, dx, dy, dt, Re)
    nx, ny = size(u)
    u_new = copy(u)
    v_new = copy(v)
    
    for i in 2:nx-1, j in 2:ny-1
        # Convective terms
        ux = u[i,j] * (u[i+1,j] - u[i-1,j])/(2*dx)
        uy = v[i,j] * (u[i,j+1] - u[i,j-1])/(2*dy)
        
        # Pressure gradient
        px = (p[i+1,j] - p[i-1,j])/(2*dx)
        
        # Viscous terms  
        uxx = (u[i+1,j] - 2*u[i,j] + u[i-1,j])/dx^2
        uyy = (u[i,j+1] - 2*u[i,j] + u[i,j-1])/dy^2
        
        u_new[i,j] = u[i,j] + dt*(-ux - uy - px + (uxx + uyy)/Re)
        
        # Similar for v-velocity
        vx = u[i,j] * (v[i+1,j] - v[i-1,j])/(2*dx)  
        vy = v[i,j] * (v[i,j+1] - v[i,j-1])/(2*dy)
        py = (p[i,j+1] - p[i,j-1])/(2*dy)
        vxx = (v[i+1,j] - 2*v[i,j] + v[i-1,j])/dx^2
        vyy = (v[i,j+1] - 2*v[i,j] + v[i,j-1])/dy^2
        
        v_new[i,j] = v[i,j] + dt*(-vx - vy - py + (vxx + vyy)/Re)
    end
    
    return u_new, v_new
end

function solve_pressure(u, v, dx, dy, dt)
    nx, ny = size(u)
    p = zeros(nx, ny)
    
    # Simplified pressure solve (you'd use iterative method in practice)
    for i in 2:nx-1, j in 2:ny-1
        div_u = (u[i+1,j] - u[i-1,j])/(2*dx) + (v[i,j+1] - v[i,j-1])/(2*dy)
        p[i,j] = -div_u/dt
    end
    
    return p
end

function apply_boundary_conditions!(u, v)
    # No-slip walls
    u[1, :] .= 0.0   # left wall
    u[:, 1] .= 0.0   # bottom wall  
    u[:, end] .= 0.0 # top wall
    
    v[1, :] .= 0.0   # left wall
    v[end, :] .= 0.0 # right wall
    v[:, 1] .= 0.0   # bottom wall
    
    # Moving lid
    u[end, :] .= 1.0
end

# Run simulation
nx, ny = 50, 50
Re = 1000.0
dt = 0.001
nsteps = 1000

u, v, p, x, y = navier_stokes_2d(nx, ny, Re, dt, nsteps)

# Create visualizations
println("Creating fluid flow visualizations...")

# Velocity magnitude
vel_mag = sqrt.(u.^2 + v.^2)
heatmap(x, y, vel_mag', title="Velocity Magnitude", xlabel="x", ylabel="y")
savefig("velocity_magnitude.png")

# Streamlines  
x_mesh = repeat(x', ny, 1)
y_mesh = repeat(y, 1, nx)
contour(x, y, p', title="Pressure Field", xlabel="x", ylabel="y")
savefig("pressure_field.png")

# Velocity vectors (subsampled)
step = 3
quiver(x[1:step:end], y[1:step:end], 
       u[1:step:end, 1:step:end]', v[1:step:end, 1:step:end]',
       title="Velocity Field", xlabel="x", ylabel="y")
savefig("velocity_vectors.png")

println("Fluid dynamics simulation completed!")
