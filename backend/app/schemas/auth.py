import unicodedata
from pydantic import (
    BaseModel,
    EmailStr,
    ConfigDict,
    SecretStr,
    Field,
    field_validator,
    model_validator,
)


class Credentials(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)
    email: EmailStr
    password: SecretStr = Field(min_length=1, max_length=128)

    @field_validator("email")
    @classmethod
    def normalize(cls, value):
        return value.strip().casefold()


class Registration(Credentials):
    name: str = Field(min_length=2, max_length=100)
    confirm_password: SecretStr = Field(min_length=1, max_length=128)

    @field_validator("name")
    @classmethod
    def full_name(cls, value):
        name = " ".join(value.split())
        if (
            len(name) < 2
            or not any(c.isalpha() for c in name)
            or any(unicodedata.category(c).startswith("C") for c in name)
        ):
            raise ValueError("Invalid full name")
        return name

    @model_validator(mode="after")
    def passwords(self):
        p = self.password.get_secret_value()
        if (
            self.password != self.confirm_password
            or len(p) < 15
            or not p.strip()
            or len(set(p)) < 3
        ):
            raise ValueError("Use a matching passphrase of 15–128 characters")
        return self


class Profile(BaseModel):
    name: str
    email: str
    expires_at: int
