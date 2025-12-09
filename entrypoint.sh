#!/bin/bash

# Exit on error
set -e

# Run migrations
echo "Running migrations..."
python manage.py migrate --noinput

# Execute the main command
exec "$@"

