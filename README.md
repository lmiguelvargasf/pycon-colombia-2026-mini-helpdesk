# Mini Helpdesk

## Setup

1. Install Python 3.14.6, create a virtual environment, and activate it:

   ```bash
   uv python install 3.14.6
   uv venv --python 3.14.6
   source .venv/bin/activate
   ```

2. Install the locked dependencies:

   ```bash
   uv sync --locked
   ```

3. Run the migrations:

   ```bash
   uv run python manage.py migrate
   ```

4. Create the sample tickets:

   ```bash
   uv run python manage.py seed_tickets
   ```

5. Start the development server:

   ```bash
   uv run python manage.py runserver
   ```

6. Run the tests:

   ```bash
   uv run python manage.py test
   ```
