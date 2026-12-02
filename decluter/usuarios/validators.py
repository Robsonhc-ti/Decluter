from django.contrib.auth.password_validation import MinimumLengthValidator
from django.core.exceptions import ValidationError


class ValidadorComprimentoSenha(MinimumLengthValidator):
    def get_error_message(self):
        return "A senha precisa ter pelo menos 8 caracteres."

    def get_help_text(self):
        return "A senha precisa ter pelo menos 8 caracteres."


class ValidadorMaiusculaMinuscula:
    mensagem = (
        "A senha precisa ter pelo menos uma letra maiúscula e uma minúscula."
    )

    def validate(self, password, user=None):
        if not any(letra.isupper() for letra in password) or not any(
            letra.islower() for letra in password
        ):
            raise ValidationError(self.mensagem, code="password_case")

    def get_help_text(self):
        return self.mensagem
