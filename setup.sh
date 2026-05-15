#!/bin/bash

# Setup script for FuxTrade Django project on PythonAnywhere

echo "Setting up FuxTrade Django on PythonAnywhere..."

# Create virtual environment (if not exists)
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3.11 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install requirements
echo "Installing dependencies..."
pip install -r requirements.txt

# Run migrations
echo "Running migrations..."
python manage.py migrate

# Collect static files
echo "Collecting static files..."
python manage.py collectstatic --noinput

echo ""
echo "Setup complete!"
echo ""
echo "Next steps:"
echo "1. Configure environment variables in PythonAnywhere Web app"
echo "2. Set up the WSGI file"
echo "3. Reload the web app"
echo ""
