import os

API_KEY = os.environ.get('OPENROUTER_API_KEY', '')
BASE_URL = os.environ.get('OPENROUTER_BASE_URL', 'https://openrouter.ai/api/v1')
MODEL = os.environ.get('OPENROUTER_MODEL', 'openrouter/free')

# Use a free model
if MODEL == 'openrouter/free':
    MODEL = 'anthropic/claude-3-haiku'
