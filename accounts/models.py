from django.contrib.auth.models import AbstractUser
from django.db import models

# Custom user model: adds a bio field and a helper for the manager role
class CustomUser(AbstractUser):
    bio = models.TextField(blank=True, default="")

    def is_manager(self):
        return self.groups.filter(name="manager").exists()

    def __str__(self):
        return self.username
