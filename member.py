"""Library member entity."""


class Member:
    """Represent a registered library member."""

    def __init__(self, member_id, name, email, active=True):
        """Create a member and validate the supplied information."""
        if not all(str(value).strip() for value in
                   (member_id, name, email)):
            raise ValueError("Member ID, name and email are required.")
        if "@" not in str(email) or "." not in str(email).split("@")[-1]:
            raise ValueError("Please enter a valid email address.")
        self.member_id = str(member_id).strip()
        self.name = str(name).strip()
        self.email = str(email).strip()
        self.active = self._to_bool(active)

    @staticmethod
    def _to_bool(value):
        """Convert CSV boolean values into Python booleans."""
        if isinstance(value, bool):
            return value
        return str(value).strip().lower() in {"true", "1", "yes"}

    def update_contact(self, name=None, email=None):
        """Update the member's name and/or email address."""
        if name is not None and name.strip():
            self.name = name.strip()
        if email is not None and email.strip():
            if "@" not in email or "." not in email.split("@")[-1]:
                raise ValueError("Please enter a valid email address.")
            self.email = email.strip()

    def deactivate(self):
        """Deactivate a member account."""
        self.active = False

    def activate(self):
        """Reactivate a member account."""
        self.active = True

    def to_dict(self):
        """Convert the member into a CSV-compatible dictionary."""
        return {
            "member_id": self.member_id,
            "name": self.name,
            "email": self.email,
            "active": self.active,
        }

    @classmethod
    def from_dict(cls, row):
        """Build a Member object from a CSV row."""
        return cls(row["member_id"], row["name"], row["email"],
                   row.get("active", True))

    def __str__(self):
        """Return a readable member description."""
        status = "Active" if self.active else "Inactive"
        return f"{self.name} ({self.member_id}) - {status}"
