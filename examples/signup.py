from validpykit import Field, Rule, Schema, validate

schema = Schema({
    "email": [Rule(validate.email, "Invalid email")],
    "username": [Rule(validate.username, "Invalid username")],
    "nickname": Field([Rule(validate.username, "Invalid nickname")],
                      optional=True, nullable=True),
}, allow_extra=False)

if __name__ == "__main__":
    for payload in [
        {"email": "hello@example.com", "username": "python_dev"},
        {"email": "bad", "username": "x"},
    ]:
        result = schema.validate(payload)
        print(result.valid, result.errors)
