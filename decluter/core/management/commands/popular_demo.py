import os
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from boards.models import Board, Coluna, Comentario, Tarefa
from cronogramas.cores import PALETA
from cronogramas.models import Cronograma, EtapaCronograma, SessaoEstudo
from projetos.models import MembroProjeto, Projeto


CONTAS_DEMO = (
    ("principal", "demo.aluno@example.invalid", "Lia"),
    ("colega", "demo.colega@example.invalid", "Noah"),
    ("amiga", "demo.amiga@example.invalid", "Iris"),
    ("colega_extra", "demo.colega2@example.invalid", "Teo"),
)


class Command(BaseCommand):
    help = "Cria dados fictícios de demonstração para a apresentação."

    def add_arguments(self, parser):
        parser.add_argument(
            "--reset",
            action="store_true",
            help="Apaga os dados vinculados às contas de demonstração antes de recriá-los.",
        )

    def handle(self, *args, **options):
        senha = os.environ.get("DEMO_PASSWORD", "")
        if not senha:
            raise CommandError(
                "Defina DEMO_PASSWORD no ambiente antes de executar este comando."
            )

        with transaction.atomic():
            if options["reset"]:
                self._apagar_dados_demo()

            usuarios = {
                chave: self._obter_usuario(email, nome, senha)
                for chave, email, nome in CONTAS_DEMO
            }
            self._obter_projetos(usuarios)
            self._obter_cronogramas(usuarios["principal"])

        self.stdout.write("Dados de demonstração preparados.")
        self.stdout.write("Contas de demonstração:")
        for _, email, _ in CONTAS_DEMO:
            self.stdout.write(email)
        self.stdout.write("A senha de todas as contas vem da variável DEMO_PASSWORD.")

    @staticmethod
    def _apagar_dados_demo():
        usuario_modelo = get_user_model()
        emails = [email for _, email, _ in CONTAS_DEMO]
        usuarios = usuario_modelo.objects.filter(email__in=emails)
        Projeto.objects.filter(criador__in=usuarios).delete()
        Cronograma.objects.filter(usuario__in=usuarios).delete()
        usuarios.delete()

    @staticmethod
    def _obter_usuario(email, nome, senha):
        usuario_modelo = get_user_model()
        email = email.strip().lower()
        username = usuario_modelo.objects.username_para_email(email)
        usuario, _ = usuario_modelo.objects.get_or_create(
            email=email,
            defaults={
                "username": username,
                "first_name": nome,
            },
        )
        usuario.username = usuario_modelo.objects.username_para_email(
            email,
            exclude_pk=usuario.pk,
        )
        usuario.first_name = nome
        usuario.is_active = True
        usuario.set_password(senha)
        usuario.save()
        return usuario

    def _obter_projetos(self, usuarios):
        projetos = (
            {
                "nome": "Projeto de demonstração",
                "descricao": "Pesquisa colaborativa sobre energia e sustentabilidade.",
                "admin": "principal",
                "membros": ["colega"],
                "tarefas": [
                    ("Definir a pergunta da pesquisa", "A fazer", "principal", 1, Tarefa.Prioridade.URGENTE, "Escolher uma pergunta clara para orientar o trabalho.", "colega", "Posso reunir algumas ideias para compararmos."),
                    ("Comparar fontes de energia", "Em andamento", "colega", -2, Tarefa.Prioridade.ALTA, "Reunir dados de fontes confiáveis.", "principal", "Depois organizamos os dados em uma tabela."),
                    ("Separar imagens para apresentação", "Concluído", "colega", 3, Tarefa.Prioridade.MEDIA, "Selecionar imagens com licença apropriada.", "principal", "As imagens já estão organizadas no material."),
                ],
            },
            {
                "nome": "Clube de Leitura",
                "descricao": "Leituras, perguntas e ideias para a conversa do grupo.",
                "admin": "amiga",
                "membros": ["principal", "colega_extra"],
                "tarefas": [
                    ("Escolher o próximo capítulo", "A fazer", "amiga", 2, Tarefa.Prioridade.MEDIA, "Definir a parte da leitura para esta semana.", "colega_extra", "Tenho duas sugestões para o grupo."),
                    ("Anotar trechos importantes", "Em andamento", "principal", -1, Tarefa.Prioridade.ALTA, "Guardar passagens para conversar depois.", "amiga", "As anotações já estão no documento compartilhado."),
                    ("Preparar perguntas para o grupo", "Concluído", "colega_extra", 4, Tarefa.Prioridade.BAIXA, "Criar perguntas abertas sobre a leitura.", "principal", "As perguntas ficaram bem interessantes."),
                ],
            },
            {
                "nome": "Matemática em Grupo",
                "descricao": "Resolução colaborativa de exercícios e revisão de conceitos.",
                "admin": "colega_extra",
                "membros": ["principal", "colega", "amiga"],
                "tarefas": [
                    ("Revisar funções", "A fazer", "colega_extra", 1, Tarefa.Prioridade.ALTA, "Rever domínio, imagem e representação gráfica.", "principal", "Separei um exemplo para resolvermos."),
                    ("Resolver lista de proporções", "Em andamento", "amiga", 3, Tarefa.Prioridade.MEDIA, "Conferir os passos e comparar estratégias.", "colega", "Posso revisar os cálculos no fim do dia."),
                    ("Organizar o resumo de álgebra", "Concluído", "principal", 6, Tarefa.Prioridade.BAIXA, "Agrupar regras e exemplos em uma página.", "colega_extra", "Resumo revisado e pronto para compartilhar."),
                    ("Conferir exercícios finais", "A fazer", "colega", -3, Tarefa.Prioridade.URGENTE, "Verificar respostas e registrar dúvidas.", "amiga", "Marquei os itens que vale a pena discutir."),
                ],
            },
        )

        for dados in projetos:
            projeto = self._obter_projeto(dados, usuarios)
            board, _ = Board.objects.get_or_create(projeto=projeto)
            colunas = self._obter_colunas(board)
            self._obter_tarefas(dados["tarefas"], colunas, usuarios)

    @staticmethod
    def _obter_projeto(dados, usuarios):
        administrador = usuarios[dados["admin"]]
        projeto = Projeto.objects.filter(
            criador=administrador,
            nome=dados["nome"],
        ).first()

        if projeto is None:
            projeto = Projeto(criador=administrador, nome=dados["nome"])

        projeto.descricao = dados["descricao"]
        projeto.save()

        participantes = {dados["admin"]: MembroProjeto.Papel.ADMIN}
        participantes.update({
            chave: MembroProjeto.Papel.MEMBRO
            for chave in dados["membros"]
        })
        for chave, papel in participantes.items():
            MembroProjeto.objects.update_or_create(
                projeto=projeto,
                usuario=usuarios[chave],
                defaults={"papel": papel},
            )
        return projeto

    @staticmethod
    def _obter_colunas(board):
        configuracoes = [
            ("A fazer", 0, False),
            ("Em andamento", 1, False),
            ("Concluído", 2, True),
        ]
        colunas = {}
        for nome, ordem, concluida in configuracoes:
            coluna = Coluna.objects.filter(board=board, nome=nome).first()
            if coluna is None and nome == "Em andamento":
                coluna = Coluna.objects.filter(board=board, nome="Fazendo").first()
            if coluna is None:
                coluna = Coluna(board=board, nome=nome)
            coluna.nome = nome
            coluna.ordem = ordem
            coluna.concluida = concluida
            coluna.save()
            colunas[nome] = coluna
        return colunas

    @staticmethod
    def _obter_tarefas(tarefas, colunas, usuarios):
        hoje = timezone.localdate()
        for (
            titulo,
            nome_coluna,
            responsavel,
            dias_ate_prazo,
            prioridade,
            descricao,
            autor_comentario,
            texto_comentario,
        ) in tarefas:
            tarefa, _ = Tarefa.objects.update_or_create(
                coluna=colunas[nome_coluna],
                titulo=titulo,
                defaults={
                    "responsavel": usuarios[responsavel],
                    "prazo": hoje + timedelta(days=dias_ate_prazo),
                    "prioridade": prioridade,
                    "descricao": descricao,
                },
            )
            Comentario.objects.get_or_create(
                tarefa=tarefa,
                usuario=usuarios[autor_comentario],
                texto=texto_comentario,
            )

    @staticmethod
    def _obter_cronogramas(usuario):
        hoje = timezone.localdate()
        configuracoes = [
            {
                "nome": "Cronograma de demonstração",
                "tema": "Energia renovável",
                "cor": PALETA[1],
                "nivel": "iniciante",
                "etapas": [
                    ("Panorama das fontes renováveis", "Conhecer as principais fontes e suas características.", 30, -2),
                    ("Como funciona a energia solar", "Entender conversão, armazenamento e aplicações.", 35, -1),
                    ("Aplicações e impactos", "Relacionar fontes renováveis a cenários do cotidiano.", 35, 1),
                ],
            },
            {
                "nome": "Matemática para o ENEM",
                "tema": "Matemática: álgebra e funções",
                "cor": PALETA[4],
                "nivel": "intermediario",
                "etapas": [
                    ("Expressões algébricas", "Revisar operações e simplificação de expressões.", 35, -3),
                    ("Funções e gráficos", "Interpretar funções e seus gráficos.", 40, -1),
                    ("Revisão de problemas", "Praticar a leitura e resolução de questões.", 30, 2),
                ],
            },
        ]

        for dados in configuracoes:
            cronograma, _ = Cronograma.objects.get_or_create(
                usuario=usuario,
                nome=dados["nome"],
                defaults={
                    "tema": dados["tema"],
                    "tempo_por_dia": "1h",
                    "nivel": dados["nivel"],
                },
            )
            cronograma.tema = dados["tema"]
            cronograma.tempo_por_dia = "1h"
            cronograma.nivel = dados["nivel"]
            cronograma.tipo = Cronograma.Tipo.TEMA
            cronograma.status = Cronograma.Status.PRONTO
            cronograma.erro = ""
            cronograma.data_inicio = hoje - timedelta(days=3)
            cronograma.dias_estudo = list(range(7))
            cronograma.cor = dados["cor"]
            cronograma.save()

            titulos = [titulo for titulo, *_ in dados["etapas"]]
            cronograma.etapas.exclude(titulo__in=titulos).delete()
            for ordem, (titulo, descricao, minutos, dias_desde_hoje) in enumerate(
                dados["etapas"]
            ):
                etapa, _ = EtapaCronograma.objects.update_or_create(
                    cronograma=cronograma,
                    titulo=titulo,
                    defaults={
                        "descricao": descricao,
                        "ordem": ordem,
                        "minutos_estimados": minutos,
                        "concluida": False,
                    },
                )
                etapa.sessoes.all().delete()
                SessaoEstudo.objects.create(
                    etapa=etapa,
                    data=hoje + timedelta(days=dias_desde_hoje),
                    minutos=minutos,
                    concluida=False,
                )
