from django.contrib.auth import get_user_model
from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from boards.models import Board, Coluna, Tarefa

from .models import MembroProjeto, Projeto


class ListaProjetosD3Tests(TestCase):
    def setUp(self):
        usuario_modelo = get_user_model()
        self.admin = usuario_modelo.objects.create_user(
            username="admin-d3",
            email="admin-d3@example.com",
            password="senha-de-teste",
        )
        self.membro = usuario_modelo.objects.create_user(
            username="membro-d3",
            email="membro-d3@example.com",
            password="senha-de-teste",
        )
        self.projeto, self.coluna_aberta, self.coluna_concluida = self.criar_projeto(
            "Projeto de teste",
            self.admin,
        )

    def criar_projeto(self, nome, admin):
        projeto = Projeto.objects.create(nome=nome, criador=admin)
        MembroProjeto.objects.create(
            projeto=projeto,
            usuario=admin,
            papel=MembroProjeto.Papel.ADMIN,
        )
        board = Board.objects.create(projeto=projeto)
        coluna_aberta = Coluna.objects.create(
            board=board,
            nome="A fazer",
            ordem=0,
            concluida=False,
        )
        coluna_concluida = Coluna.objects.create(
            board=board,
            nome="Concluído",
            ordem=1,
            concluida=True,
        )
        return projeto, coluna_aberta, coluna_concluida

    def test_lista_mostra_membros_e_progresso_das_tarefas(self):
        MembroProjeto.objects.create(
            projeto=self.projeto,
            usuario=self.membro,
            papel=MembroProjeto.Papel.MEMBRO,
        )
        Tarefa.objects.create(coluna=self.coluna_concluida, titulo="Concluída 1")
        Tarefa.objects.create(coluna=self.coluna_concluida, titulo="Concluída 2")
        Tarefa.objects.create(coluna=self.coluna_aberta, titulo="Em andamento")
        self.client.force_login(self.admin)

        resposta = self.client.get(reverse("projetos:lista"))

        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, "2 membros")
        self.assertContains(resposta, "67%")
        self.assertContains(resposta, 'aria-label="Criar projeto"')
        self.assertContains(resposta, "Editar")
        self.assertContains(resposta, "Excluir")

    def test_menu_de_gerenciamento_nao_aparece_para_membro(self):
        MembroProjeto.objects.create(
            projeto=self.projeto,
            usuario=self.membro,
            papel=MembroProjeto.Papel.MEMBRO,
        )
        self.client.force_login(self.membro)

        resposta = self.client.get(reverse("projetos:lista"))

        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, "Projeto de teste")
        self.assertNotContains(resposta, "Ações do projeto")
        self.assertNotContains(resposta, "Excluir")

    def test_lista_mostra_progresso_zero_quando_nao_ha_tarefas(self):
        self.client.force_login(self.admin)

        resposta = self.client.get(reverse("projetos:lista"))

        self.assertContains(resposta, "0%")
        self.assertContains(resposta, "1 membro")

    def test_numero_de_queries_nao_cresce_com_a_quantidade_de_projetos(self):
        self.client.force_login(self.admin)
        url = reverse("projetos:lista")
        self.client.get(url)

        with CaptureQueriesContext(connection) as poucas_queries:
            resposta = self.client.get(url)
        self.assertEqual(resposta.status_code, 200)

        for indice in range(5):
            self.criar_projeto(f"Projeto adicional {indice}", self.admin)

        with CaptureQueriesContext(connection) as muitas_queries:
            resposta = self.client.get(url)
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(len(poucas_queries), len(muitas_queries))
