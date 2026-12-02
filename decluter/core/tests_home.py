from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class HomePublicaTests(TestCase):
    def test_visitante_ve_home_publica_com_links_de_acesso(self):
        resposta = self.client.get(reverse("dashboard"))

        self.assertEqual(resposta.status_code, 200)
        self.assertTemplateUsed(resposta, "core/home.html")
        self.assertContains(
            resposta,
            "Organize seus estudos e trabalhos em só um lugar",
        )
        self.assertContains(resposta, "ENTRAR")
        self.assertContains(resposta, "CRIAR CONTA")
        self.assertContains(
            resposta,
            f'href="{reverse("usuarios:auth")}?modo=cadastro"',
            html=False,
        )

    def test_usuario_autenticado_ve_dashboard_na_url_inicial(self):
        usuario = get_user_model().objects.create_user(
            username="aluno",
            email="aluno@example.com",
            password="senha-de-teste",
        )
        self.client.force_login(usuario)

        resposta = self.client.get(reverse("dashboard"))

        self.assertEqual(resposta.status_code, 200)
        self.assertTemplateUsed(resposta, "core/dashboard.html")
        self.assertContains(resposta, "Olá, aluno")
        self.assertNotContains(
            resposta,
            "Organize seus estudos e trabalhos em só um lugar",
        )
