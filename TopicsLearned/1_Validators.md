# Pydantic v2 Validators: Rule of Thumb Notes

### 1. The Core Golden Rule
> **Does the object instance (`self`) exist yet?**
* **No** $\rightarrow$ It **must** be a `@classmethod` (uses `cls`).
* **Yes** $\rightarrow$ It **must** be an instance method (uses `self`).

---

### 2. Method Signatures Cheat Sheet

| Validator Type | Mode | Method Decorator | First Argument | Input Data Type |
| :--- | :--- | :--- | :--- | :--- |
| **`@field_validator`** | *Any mode* | `@classmethod` | `cls` | The field value |
| **`@model_validator`** | `mode='before'` | `@classmethod` | `cls` | Raw input data (`dict`) |
| **`@model_validator`** | `mode='after'` | *None* | `self` | Model instance |

---

### 3. When to Use Which Tool

#### Use `@field_validator` when:
* You are checking or cleaning **one specific field** in isolation.
* *Example*: Capitalising a string, stripping whitespace, or checking a number range.

#### Use `@model_validator(mode='before')` when:
* You need to change the **raw input data structure** before Pydantic looks at it.
* *Example*: Renaming input keys from an old API payload, or converting an input string into a dictionary.

#### Use `@model_validator(mode='after')` when:
* You need to perform **cross-field validation** using fully clean, type-safe data.
* *Example*: Checking if `end_date > start_date`, or confirming `password == confirm_password`.

---

### 4. Field Validator Modes at a Glance

* **`mode='after'` (Default)**: Runs on **clean data**. The value matches the type hint. Use this for 90% of field validation tasks.
* **`mode='before'`**: Runs on **raw data**. The value is exactly what the user typed. Use this to convert or fix types (e.g., turning a comma-separated string into a list).

---

### 5. Common Pitfalls to Avoid
* ❌ **Do not** use `@validator` or `@root_validator`. These belong to Pydantic v1 and are deprecated.
* ❌ **Do not** forget to return the value at the end of `@field_validator` or `@model_validator`. If you forget, your data will unexpectedly turn into `None`.
* ❌ **Do not** try to read other fields using `self` inside a field validator. Use `@model_validator(mode='after')` instead.
