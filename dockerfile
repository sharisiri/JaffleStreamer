# Step 1: Use an official Python runtime as a parent image
# Using a specific version is good practice for reproducibility
FROM python:3.12-slim

# Step 2: Set the working directory in the container
WORKDIR /app

# Step 3: Copy the requirements file first to leverage Docker's layer caching.
# This way, dependencies are only re-installed if requirements.txt changes.
COPY requirements.txt .

# Step 4: Install any needed packages specified in requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Step 5: Copy the rest of your application's code into the container
# This copies the 'jafgen' directory and any other necessary files.
COPY jafgen/ ./jafgen/

# Step 6: Specify the command to run on container startup.
# This executes your project as a module and passes the 'stream' argument to your CLI.
CMD ["python", "-m", "jafgen", "stream"]