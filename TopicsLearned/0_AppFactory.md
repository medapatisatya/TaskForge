# FastAPI App Factory

---

### Application Factory
Instead of declaring application entry point globally we declare it inside a function.

We will call the function to get the app object when we want to start the server or run the tests.

### FastAPI
We can declare FastAPI app initilization inside a function.

Also, we can declare all its sub routes inside functions as well.

### How to run.
<code>
uvicorn app.main:create_app --factory --reload --port 8000
</code>

### General things
- FastAPI builds on top of Starlette, which strictly enforces that every single route URL pattern must begin with a forward slash.