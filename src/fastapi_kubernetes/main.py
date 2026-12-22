from fastapi import FastAPI

app = FastAPI()

@app.get("/") # http://127.0.0.1:8000/ When someone visits this URL, FastAPI executes the home() function.
def home():
    return {"message": "Hello from Kubernentes!"}
# For now, it simply returns a welcome message.
# In a real application, it might return general information about the API.


@app.get("/health") # http://127.0.0.1:8000/health When someone visits this URL, FastAPI executes the health() function.
def health():
    return {"status": "healthy I say"}

# Health endpoint (/health)
#
# This is particularly interesting because we're learning Kubernetes!
#
# Imagine Kubernetes is managing our application. It needs a way to check whether our application is working.
#
# We can give Kubernetes a URL to check: /health
# If the application responds successfully, Kubernetes knows that the health check passed.
