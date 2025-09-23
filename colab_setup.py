"""
Google Colab Setup Script for Physics Simulation System
Run this in a Colab cell to set up the environment
"""

import os
import subprocess
import sys

def setup_colab_environment():
    """Setup the physics simulation system in Google Colab"""
    
    print("🚀 Setting up Physics Simulation System in Google Colab...")
    
    # Install Julia
    print("📦 Installing Julia...")
    os.system("wget https://julialang-s3.julialang.org/bin/linux/x64/1.8/julia-1.8.5-linux-x86_64.tar.gz")
    os.system("tar -xzf julia-1.8.5-linux-x86_64.tar.gz")
    os.system("sudo mv julia-1.8.5 /opt/")
    os.system("sudo ln -s /opt/julia-1.8.5/bin/julia /usr/local/bin/julia")
    
    # Install Julia packages
    print("📚 Installing Julia packages...")
    julia_packages = """
    using Pkg
    Pkg.add("DifferentialEquations")
    Pkg.add("Plots")
    Pkg.add("CSV")
    Pkg.add("DataFrames")
    Pkg.add("PlotlyJS")
    """
    
    with open("install_packages.jl", "w") as f:
        f.write(julia_packages)
    
    os.system("julia install_packages.jl")
    
    # Install Python requirements
    print("🐍 Installing Python packages...")
    requirements = [
        "pyautogen==0.2.18",
        "flask==2.3.3",
        "requests==2.31.0",
        "google-auth==2.23.3",
        "google-auth-oauthlib==1.1.0", 
        "google-auth-httplib2==0.1.1",
        "google-api-python-client==2.103.0",
        "pydrive2==1.17.0",
        "julia==0.6.1",
        "python-dotenv==1.0.0",
        "pyngrok==7.0.0",
        "openai==1.3.0"
    ]
    
    for req in requirements:
        subprocess.check_call([sys.executable, "-m", "pip", "install", req])
    
    # Setup ngrok for webhook access
    print("🌐 Setting up ngrok...")
    os.system("wget https://bin.equinox.io/c/4VmDzA7iaHb/ngrok-stable-linux-amd64.zip")
    os.system("unzip ngrok-stable-linux-amd64.zip")
    os.system("chmod +x ngrok")
    
    # Create service account file template
    print("🔑 Creating service account template...")
    service_account_template = {
        "type": "service_account",
        "project_id": "your-project-id",
        "private_key_id": "your-private-key-id",
        "private_key": "-----BEGIN PRIVATE KEY-----\\n...\\n-----END PRIVATE KEY-----\\n",
        "client_email": "your-service-account@your-project.iam.gserviceaccount.com",
        "client_id": "your-client-id",
        "auth_uri": "https://accounts.google.com/o/oauth2/auth",
        "token_uri": "https://oauth2.googleapis.com/token"
    }
    
    import json
    with open("service_account_template.json", "w") as f:
        json.dump(service_account_template, f, indent=2)
    
    # Create environment file
    print("📄 Creating .env template...")
    env_template = """# Google Drive Configuration
GOOGLE_DRIVE_FOLDER_ID=your_folder_id_here
GOOGLE_SERVICE_ACCOUNT_FILE=service_account.json

# Webhook Configuration  
WEBHOOK_URL=https://your-webhook-url.com/notify

# Julia Configuration
JULIA_EXECUTABLE=julia
"""
    
    with open(".env.template", "w") as f:
        f.write(env_template)
    
    print("✅ Setup complete!")
    print("\n📋 Next steps:")
    print("1. Set up Google Drive API credentials")
    print("2. Configure webhook URL")
    print("3. Update .env file with your settings")
    print("4. Run the simulation system!")

if __name__ == "__main__":
    setup_colab_environment()