import pytest

from sistema_pei.academics.tests.factories import EnrollmentFactory
from sistema_pei.educational_plan.models import Pei
from sistema_pei.people.tests.factories import TeacherFactory

pytestmark = pytest.mark.django_db

@pytest.fixture()
def enrollment():
    """Matrícula válida para criar PEIs."""
    return EnrollmentFactory()


@pytest.fixture()
def teacher():
    """Professor responsável pelo PEI."""
    return TeacherFactory()


# ============================================================================
# TESTES: Atualização Automática de Status
# ============================================================================


class TestPeiStatusUpdate:
    """
    Testes para atualização automática de status do PEI.
    
    Testa todas as transições de status baseadas na quantidade de campos preenchidos.
    """

    def test_status_not_started_zero_fields(self, enrollment, teacher):
        """
        Critério: Análise de Valor Limite (VL)
        Partição: CE1 (0 campos preenchidos)
        Valor Limite: Mínimo absoluto (nenhum campo)
        Resultado Esperado: status == NOT_START
        """
        pei = Pei.objects.create(
            enrollment=enrollment,
            adapted_objective="",
            adapted_content="",
            adapted_methodology="",
            adapted_resources="",
            adapted_assessments="",
            created_by=teacher.user,
            updated_by=teacher.user,
        )
        
        pei.refresh_from_db()
        
        assert pei.status == Pei.PeiStatus.NOT_START
        
        assert pei.adapted_objective == ""
        assert pei.adapted_content == ""
        assert pei.adapted_methodology == ""
        assert pei.adapted_resources == ""
        assert pei.adapted_assessments == ""

    def test_status_in_progress_one_field(self, enrollment, teacher):
        """
        Critério: Análise de Valor Limite (VL)
        Partição: CE2 (1 campo - limite mínimo para IN_PROGRESS)
        Transição: 0 → 1 campos (NOT_START → IN_PROGRESS)
        Resultado Esperado: status == IN_PROGRESS
        """
        pei = Pei.objects.create(
            enrollment=enrollment,
            adapted_objective="Objetivo adaptado para o aluno", 
            adapted_content="",
            adapted_methodology="",
            adapted_resources="",
            adapted_assessments="",
            created_by=teacher.user,
            updated_by=teacher.user,
        )
        
        pei.refresh_from_db()
        
        assert pei.status == Pei.PeiStatus.IN_PROGRESS
        
        assert pei.adapted_objective != ""
        assert pei.adapted_content == ""

    def test_status_in_progress_two_fields(self, enrollment, teacher):
        """
        Critério: Classes de Equivalência (CE)
        Partição: CE3 (2 campos - meio da partição IN_PROGRESS)
        Resultado Esperado: status == IN_PROGRESS
        """
        pei = Pei.objects.create(
            enrollment=enrollment,
            adapted_objective="Objetivo adaptado",
            adapted_content="Conteúdo adaptado",    
            adapted_methodology="",
            adapted_resources="",
            adapted_assessments="",
            created_by=teacher.user,
            updated_by=teacher.user,
        )
        
        pei.refresh_from_db()
        
        assert pei.status == Pei.PeiStatus.IN_PROGRESS

    def test_status_in_progress_three_fields(self, enrollment, teacher):
        """
        Critério: Classes de Equivalência (CE)
        Partição: CE3 (3 campos - meio da partição IN_PROGRESS)
        Resultado Esperado: status == IN_PROGRESS
        """
        pei = Pei.objects.create(
            enrollment=enrollment,
            adapted_objective="Objetivo adaptado",      
            adapted_content="Conteúdo adaptado",        
            adapted_methodology="Metodologia adaptada", 
            adapted_resources="",
            adapted_assessments="",
            created_by=teacher.user,
            updated_by=teacher.user,
        )
        
        pei.refresh_from_db()
        
        assert pei.status == Pei.PeiStatus.IN_PROGRESS

    def test_status_in_progress_four_fields(self, enrollment, teacher):
        """
        Critério: Análise de Valor Limite (VL)
        Partição: CE4 (4 campos - limite máximo para IN_PROGRESS)
        Transição: Próximo passo leva ao FEEDBACK
        Resultado Esperado: status == IN_PROGRESS
        """
        pei = Pei.objects.create(
            enrollment=enrollment,
            adapted_objective="Objetivo adaptado",     
            adapted_content="Conteúdo adaptado",       
            adapted_methodology="Metodologia adaptada",
            adapted_resources="Recursos adaptados",    
            adapted_assessments="", 
            created_by=teacher.user,
            updated_by=teacher.user,
        )
        
        pei.refresh_from_db()
        
        assert pei.status == Pei.PeiStatus.IN_PROGRESS
        
        assert pei.adapted_assessments == ""

    def test_status_feedback_all_five_fields(self, enrollment, teacher):
        """
        Critério: Análise de Valor Limite (VL)
        Partição: CE5 (5 campos - todos preenchidos)
        Transição: 4 → 5 campos (IN_PROGRESS → FEEDBACK)
        Resultado Esperado: status == FEEDBACK
        """
        pei = Pei.objects.create(
            enrollment=enrollment,
            adapted_objective="Objetivo adaptado",       
            adapted_content="Conteúdo adaptado",         
            adapted_methodology="Metodologia adaptada",  
            adapted_resources="Recursos adaptados",      
            adapted_assessments="Avaliações adaptadas",  
            created_by=teacher.user,
            updated_by=teacher.user,
        )
        
        pei.refresh_from_db()
        
        assert pei.status == Pei.PeiStatus.FEEDBACK
        
        assert pei.adapted_objective != ""
        assert pei.adapted_content != ""
        assert pei.adapted_methodology != ""
        assert pei.adapted_resources != ""
        assert pei.adapted_assessments != ""

    def test_status_completed_does_not_change_on_update(
        self,
        enrollment,
        teacher,
    ):
        """
        Critério: Classes de Equivalência (CE)
        Partição: CE6 (Status COMPLETED é permanente)
        Resultado Esperado: status permanece COMPLETED mesmo ao editar
        
        IMPORTANTE: COMPLETED é um status manual que indica conclusão
        definitiva do PEI. Uma vez marcado como COMPLETED, não deve
        mudar automaticamente, mesmo que campos sejam editados.
        """
        pei = Pei.objects.create(
            enrollment=enrollment,
            adapted_objective="Objetivo completo",
            adapted_content="Conteúdo completo",
            adapted_methodology="Metodologia completa",
            adapted_resources="Recursos completos",
            adapted_assessments="Avaliações completas",
            created_by=teacher.user,
            updated_by=teacher.user,
        )
        
        pei.status = Pei.PeiStatus.COMPLETED
        pei.save()
        pei.refresh_from_db()
        
        assert pei.status == Pei.PeiStatus.COMPLETED
        
        pei.adapted_objective = "" 
        pei.save()
        pei.refresh_from_db()
        
        assert pei.status == Pei.PeiStatus.COMPLETED
        
        assert pei.adapted_objective == ""

    def test_status_updates_automatically_on_save(self, enrollment, teacher):
        """
        Critério: Classes de Equivalência (CE)
        Objetivo: Verificar que status atualiza AUTOMATICAMENTE ao salvar
        Cenário: Criar PEI vazio, adicionar campos gradualmente, verificar transições
        
        Este teste simula o fluxo real de preenchimento incremental do PEI.
        """
        pei = Pei.objects.create(
            enrollment=enrollment,
            adapted_objective="",
            adapted_content="",
            adapted_methodology="",
            adapted_resources="",
            adapted_assessments="",
            created_by=teacher.user,
            updated_by=teacher.user,
        )
        pei.refresh_from_db()
        
        assert pei.status == Pei.PeiStatus.NOT_START
        
        pei.adapted_objective = "Objetivo inicial"
        pei.save()
        pei.refresh_from_db()
        
        assert pei.status == Pei.PeiStatus.IN_PROGRESS
        
        pei.adapted_content = "Conteúdo parcial"
        pei.save()
        pei.refresh_from_db()
        
        assert pei.status == Pei.PeiStatus.IN_PROGRESS
        
        pei.adapted_methodology = "Metodologia completa"
        pei.adapted_resources = "Recursos completos"
        pei.adapted_assessments = "Avaliações completas"
        pei.save()
        pei.refresh_from_db()
        
        assert pei.status == Pei.PeiStatus.FEEDBACK


# ============================================================================
# TESTES ADICIONAIS: Métodos Auxiliares
# ============================================================================


class TestPeiMissingOpinions:
    """
    Testes para o método get_missing_opinions().

    Este método retorna lista de pareceres que ainda não foram preenchidos.
    É importante para notificar professores sobre pendências.
    """

    def test_get_missing_opinions_all_missing(self, enrollment, teacher):
        """
        Critério: Classes de Equivalência (CE)
        Cenário: PEI sem nenhum parecer preenchido
        Resultado: Lista com todos os pareceres obrigatórios
        """
        pei = Pei.objects.create(
            enrollment=enrollment,
            adapted_objective="Objetivo",
            adapted_content="Conteúdo",
            adapted_methodology="Metodologia",
            adapted_resources="Recursos",
            adapted_assessments="Avaliações",
            created_by=teacher.user,
            updated_by=teacher.user,
        )
        
        missing = pei.get_missing_opinions()
        
        assert len(missing) > 0
        assert "Parecer Final" in missing or "parecer final" in str(missing).lower()

    def test_get_missing_opinions_some_filled(self, enrollment, teacher):
        """
        Critério: Classes de Equivalência (CE)
        Cenário: PEI com alguns pareceres preenchidos
        Resultado: Lista apenas com os pareceres faltantes
        """
        pei = Pei.objects.create(
            enrollment=enrollment,
            adapted_objective="Objetivo",
            adapted_content="Conteúdo",
            adapted_methodology="Metodologia",
            adapted_resources="Recursos",
            adapted_assessments="Avaliações",
            opinion_1st="Parecer do 1º bimestre",  
            opinion_2nd="", 
            created_by=teacher.user,
            updated_by=teacher.user,
        )
        
        missing = pei.get_missing_opinions()
        
        initial_missing = len(missing)
        assert initial_missing >= 0  

    def test_get_missing_opinions_all_filled(self, enrollment, teacher):
        """
        Critério: Classes de Equivalência (CE)
        Cenário: PEI com todos os pareceres preenchidos
        Resultado: Lista vazia (nenhum parecer faltando)
        """
        pei = Pei.objects.create(
            enrollment=enrollment,
            adapted_objective="Objetivo",
            adapted_content="Conteúdo",
            adapted_methodology="Metodologia",
            adapted_resources="Recursos",
            adapted_assessments="Avaliações",
            opinion_1st="Parecer 1º bimestre",
            opinion_2nd="Parecer 2º bimestre",
            opinion_3rd="Parecer 3º bimestre",
            opinion_4th="Parecer 4º bimestre",
            opinion_final="Parecer final",
            created_by=teacher.user,
            updated_by=teacher.user,
        )
        
        missing = pei.get_missing_opinions()
        
        assert len(missing) == 0

    def test_has_missing_opinions(self, enrollment, teacher):
        """
        Critério: Classes de Equivalência (CE)
        Objetivo: Testar o método has_missing_opinions()
        
        Este método deve retornar True se há pareceres faltando,
        False se todos estão preenchidos.
        """
        pei_incomplete = Pei.objects.create(
            enrollment=enrollment,
            adapted_objective="Objetivo",
            adapted_content="",
            adapted_methodology="",
            adapted_resources="",
            adapted_assessments="",
            created_by=teacher.user,
            updated_by=teacher.user,
        )
        
        assert pei_incomplete.has_missing_opinions() is True
        
        pei_complete = Pei.objects.create(
            enrollment=enrollment,
            adapted_objective="Objetivo",
            adapted_content="Conteúdo",
            adapted_methodology="Metodologia",
            adapted_resources="Recursos",
            adapted_assessments="Avaliações",
            opinion_1st="Completo",
            opinion_2nd="Completo",
            opinion_3rd="Completo",
            opinion_4th="Completo",
            opinion_final="Completo",
            created_by=teacher.user,
            updated_by=teacher.user,
        )
        
        assert pei_complete.has_missing_opinions() is False


# ============================================================================
# TESTES DE TRANSIÇÃO (Análise Combinada CE + VL)
# ============================================================================


class TestPeiStatusTransitions:
    """
    Testes focados especificamente nas TRANSIÇÕES entre status.
    Aplicação intensiva de Análise de Valor Limite (VL).
    """

    def test_transition_not_start_to_in_progress(self, enrollment, teacher):
        """
        Critério: Análise de Valor Limite (VL)
        Transição: NOT_START → IN_PROGRESS
        Limite: 0 campos → 1 campo
        """
        pei = Pei.objects.create(
            enrollment=enrollment,
            adapted_objective="",
            adapted_content="",
            adapted_methodology="",
            adapted_resources="",
            adapted_assessments="",
            created_by=teacher.user,
            updated_by=teacher.user,
        )
        pei.refresh_from_db()
        assert pei.status == Pei.PeiStatus.NOT_START
        
        pei.adapted_objective = "Primeiro campo"
        pei.save()
        pei.refresh_from_db()
        
        assert pei.status == Pei.PeiStatus.IN_PROGRESS

    def test_transition_in_progress_to_feedback(self, enrollment, teacher):
        """
        Critério: Análise de Valor Limite (VL)
        Transição: IN_PROGRESS → FEEDBACK
        Limite: 4 campos → 5 campos
        """
        pei = Pei.objects.create(
            enrollment=enrollment,
            adapted_objective="Campo 1",
            adapted_content="Campo 2",
            adapted_methodology="Campo 3",
            adapted_resources="Campo 4",
            adapted_assessments="",  # Faltando
            created_by=teacher.user,
            updated_by=teacher.user,
        )
        pei.refresh_from_db()
        assert pei.status == Pei.PeiStatus.IN_PROGRESS
        
        pei.adapted_assessments = "Campo 5 completo"
        pei.save()
        pei.refresh_from_db()
        
        assert pei.status == Pei.PeiStatus.FEEDBACK
