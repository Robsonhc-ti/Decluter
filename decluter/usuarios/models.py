import hashlib

from django.contrib.auth.models import AbstractUser, UserManager
from django.db import models

from core.models import ModeloBase


class UsuarioManager(UserManager):
    def username_para_email(self, email, exclude_pk=None):
        email = email.strip().lower()
        max_length = self.model._meta.get_field("username").max_length
        hash_email = hashlib.sha256(email.encode("utf-8")).hexdigest()

        for tentativa in range(1000):
            if len(email) <= max_length and tentativa == 0:
                username = email
            else:
                sufixo = (
                    hash_email[:8]
                    if tentativa == 0
                    else f"{hash_email[:6]}{tentativa:02d}"
                )
                sufixo = f"-{sufixo}"
                username = f"{email[:max_length - len(sufixo)]}{sufixo}"

            usuarios = self.filter(username__iexact=username)
            if exclude_pk is not None:
                usuarios = usuarios.exclude(pk=exclude_pk)
            if not usuarios.exists():
                return username

        raise ValueError("Não foi possível gerar um username único para este e-mail.")

    def create_user(self, username=None, email=None, password=None, **extra_fields):
        if not email:
            raise ValueError("O e-mail deve ser informado.")

        email = email.strip().lower()
        username = self.username_para_email(email)
        return super().create_user(username, email, password, **extra_fields)

    def create_superuser(
        self, username=None, email=None, password=None, **extra_fields
    ):
        if not email:
            raise ValueError("O e-mail deve ser informado.")

        email = email.strip().lower()
        username = self.username_para_email(email)
        return super().create_superuser(username, email, password, **extra_fields)

    def get_by_natural_key(self, username):
        return self.get(email__iexact=username.strip())


class Usuario(AbstractUser, ModeloBase):
    email = models.EmailField(unique=True)

    objects = UsuarioManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    def save(self, *args, **kwargs):
        if self.email:
            self.email = self.email.strip().lower()
            if self._state.adding or not self.username:
                self.username = type(self).objects.username_para_email(
                    self.email,
                    exclude_pk=self.pk,
                )
        return super().save(*args, **kwargs)

    def nome_exibicao(self):
        if self.first_name.strip():
            return self.first_name.strip()

        parte_email = (self.email or "").split("@", 1)[0]
        return parte_email[:1].upper() + parte_email[1:]

    def __str__(self):
        return self.email
