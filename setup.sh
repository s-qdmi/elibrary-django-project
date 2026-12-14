#!/bin/bash

echo "=== eLibrary Setup ==="

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install --upgrade pip -q
pip install -r requirements.txt -q

# Create .env file
if [ ! -f ".env" ]; then
    echo "Creating .env file..."
    SECRET_KEY=$(python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())")
    echo "SECRET_KEY='$SECRET_KEY'" > .env
    echo "DEBUG=True" >> .env
fi

# Run migrations
echo "Running migrations..."
python manage.py makemigrations
python manage.py migrate

# Create superuser
echo "Creating superuser..."
python manage.py createsuperuser

echo ""
echo "=== Setup Complete ==="
echo "Run the server by running manage.py with python using the command:"
echo "python manage.py runserver"