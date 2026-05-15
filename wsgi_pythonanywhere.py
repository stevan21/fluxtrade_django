"""
WSGI config for FuxTrade Django on PythonAnywhere

Copy the content of this file into the WSGI configuration file on PythonAnywhere.
PythonAnywhere will provide a file at: /var/www/fluxtradee_pythonanywhere_com_wsgi.py

This should be copied into that file.
"""

import os
import sys

# Add your project directory to the sys.path
path = '/home/fluxtradee/fuxtrade_django'
if path not in sys.path:
    sys.path.append(path)

# Change to the project directory
os.chdir(path)

# Set the Django settings module
os.environ['DJANGO_SETTINGS_MODULE'] = 'fuxtrade_django.settings'

# Import the Django WSGI application
from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
