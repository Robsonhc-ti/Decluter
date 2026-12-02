from django import forms
from django.contrib.auth.forms import PasswordChangeForm, UserCreationForm

from .models import Usuario


class CadastroForm(UserCreationForm):
    username = None
    nome_completo = forms.CharField(
        label="Nome completo",
        error_messages={"required": "Informe seu nome completo."},
    )
    email = forms.EmailField(
        label="E-mail",
        error_messages={
            "required": "Informe seu e-mail.",
            "invalid": "Informe um e-mail válido.",
        },
    )
    password1 = forms.CharField(
        label="Senha",
        strip=False,
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
        help_text="Mínimo de 8 caracteres, com letra maiúscula e minúscula.",
        error_messages={"required": "Informe sua senha."},
    )
    password2 = forms.CharField(
        label="Confirmar senha",
        strip=False,
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
        error_messages={"required": "Confirme sua senha."},
    )
    error_messages = {
        **UserCreationForm.error_messages,
        "password_mismatch": "As senhas informadas não coincidem.",
    }

    class Meta:
        model = Usuario
        fields = ["email"]

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        usuarios = Usuario._default_manager.filter(email__iexact=email)
        if self.instance.pk:
            usuarios = usuarios.exclude(pk=self.instance.pk)
        if usuarios.exists():
            raise forms.ValidationError(
                "Este e-mail já está cadastrado. Tente entrar na sua conta."
            )
        return email

    def save(self, commit=True):
        usuario = super().save(commit=False)
        usuario.email = self.cleaned_data["email"]
        partes_nome = self.cleaned_data["nome_completo"].split(maxsplit=1)
        usuario.first_name = partes_nome[0]
        usuario.last_name = partes_nome[1] if len(partes_nome) > 1 else ""
        usuario.username = Usuario.objects.username_para_email(
            usuario.email,
            exclude_pk=usuario.pk,
        )
        if commit:
            usuario.save()
        return usuario


class PerfilForm(forms.ModelForm):
    class Meta:
        model = Usuario
        fields = ["first_name", "last_name"]
        labels = {
            "first_name": "Nome",
            "last_name": "Sobrenome",
        }


class AlterarSenhaForm(PasswordChangeForm):
    error_messages = {
        **PasswordChangeForm.error_messages,
        "password_incorrect": "Senha atual incorreta. Confira e tente novamente.",
    }