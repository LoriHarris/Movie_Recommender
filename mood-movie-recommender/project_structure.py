# Create a project structure script
import os

# Define project directories
directories = [
    "data",                 # Raw and processed data
    "data/raw",             # Original data files
    "data/processed",       # Cleaned and processed data
    "models",               # Trained models
    "notebooks",            # Jupyter notebooks
    "src",                  # Source code
    "src/data",             # Data processing scripts
    "src/features",         # Feature engineering
    "src/models",           # Model training and evaluation
    "src/visualization",    # Visualization scripts
    "reports",              # Generated reports
    "reports/figures"       # Generated figures
]

# Create directories
for directory in directories:
    os.makedirs(directory, exist_ok=True)
    print(f"Created {directory}/")

# Create empty __init__.py files for Python packages
for directory in directories:
    if directory.startswith("src"):
        init_file = os.path.join(directory, "__init__.py")
        with open(init_file, 'w') as f:
            pass
        print(f"Created {init_file}")

print("Project structure initialized!")