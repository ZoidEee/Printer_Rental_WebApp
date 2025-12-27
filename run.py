from app import create_app
import os

# Load environment variables from .env file
from dotenv import load_dotenv

load_dotenv()

app = create_app()

if __name__ == '__main__':
    # Ensure instance folder exists
    instance_path = os.path.join(os.path.dirname(__file__), 'instance')
    if not os.path.exists(instance_path):
        os.makedirs(instance_path)

    app.run(debug=True)