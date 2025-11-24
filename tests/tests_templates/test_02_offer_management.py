import pytest
from django.core.exceptions import ValidationError

from sistema_pei.academics.models import Offer, Enrollment
from sistema_pei.academics.tests.factories import (
    CourseFactory,
    OfferFactory,
    StudentFactory,
)
from sistema_pei.educational_plan.models import Pei
from sistema_pei.users.tests.factories import UserFactory

pytestmark = pytest.mark.django_db

@pytest.fixture()
def user():
    """Usuário para usar nos testes."""
    return UserFactory()


@pytest.fixture()
def course():
    """Curso válido para testes."""
    return CourseFactory()


@pytest.fixture()
def open_offer(course):
    """Oferta aberta para testes."""
    return OfferFactory(
        status=Offer.OfferStatus.OPEN,
        course=course,
    )


@pytest.fixture()
def closed_offer(course):
    """Oferta fechada para testes."""
    return OfferFactory(
        status=Offer.OfferStatus.CLOSED,
        course=course,
    )


class TestOfferAddStudent:
    """
    Testes para adicionar aluno em oferta (offer.add_student).

    Regra: Apenas ofertas ABERTAS aceitam novos alunos.
    Aluno não pode estar duplicado na mesma oferta.
    """

    def test_add_student_to_open_offer_success(self, open_offer, user):
        """
        Critério: Classes de Equivalência (CE)
        Partição: CE1 (Válida - oferta aberta, aluno novo)
        Resultado Esperado: Matrícula criada com sucesso
        """
        student = StudentFactory(course=open_offer.course)
        
        initial_count = Enrollment.objects.filter(offer=open_offer).count()
        
        enrollment = open_offer.add_student(student, user)
        
        assert enrollment is not None
        assert enrollment.student == student
        assert enrollment.offer == open_offer
        assert enrollment.pk is not None  
        
        final_count = Enrollment.objects.filter(offer=open_offer).count()
        assert final_count == initial_count + 1

    def test_add_student_to_closed_offer_fails(self, closed_offer, user):
        """
        Critério: Classes de Equivalência (CE)
        Partição: CE2 (Inválida - oferta fechada)
        Resultado Esperado: ValidationError - oferta não aceita novos alunos
        """
        student = StudentFactory(course=closed_offer.course)
        
        with pytest.raises(ValidationError) as exc_info:
            closed_offer.add_student(student, user)
        
        error_message = str(exc_info.value)
        assert "fechada" in error_message.lower() or "closed" in error_message.lower()
        
        assert not Enrollment.objects.filter(
            offer=closed_offer,
            student=student
        ).exists()

    def test_add_duplicate_student_fails(self, open_offer, user):
        """
        Critério: Classes de Equivalência (CE)
        Partição: CE3 (Inválida - aluno já matriculado)
        Resultado Esperado: ValidationError - aluno já está na oferta
        """
        student = StudentFactory(course=open_offer.course)
        first_enrollment = open_offer.add_student(student, user)
        assert first_enrollment is not None
        
        with pytest.raises(ValidationError) as exc_info:
            open_offer.add_student(student, user)
        
        error_message = str(exc_info.value)
        assert "já matriculado" in error_message.lower() or "duplicate" in error_message.lower() or "already" in error_message.lower()
        
        enrollment_count = Enrollment.objects.filter(
            offer=open_offer,
            student=student
        ).count()
        assert enrollment_count == 1

    def test_add_student_creates_enrollment_with_correct_data(
        self,
        open_offer,
        user,
    ):
        """
        Critério: Classes de Equivalência (CE)
        Cenário: Verificar dados da matrícula criada
        Resultado Esperado: created_by, updated_by e outros campos corretos
        """
        student = StudentFactory(course=open_offer.course)
        
        enrollment = open_offer.add_student(student, user)
        
        assert enrollment.created_by == user
        assert enrollment.updated_by == user
        
        assert enrollment.student == student
        assert enrollment.offer == open_offer
        
        assert Enrollment.objects.filter(id=enrollment.id).exists()
        
        assert enrollment in open_offer.enrollments.all()


# ============================================================================
# TESTES: Remover Aluno de Oferta
# ============================================================================


class TestOfferRemoveStudent:
    """
    Testes para remover aluno de oferta (offer.remove_student).
    
    Regra: Remove matrícula e DELETA automaticamente PEIs associados.
    """

    def test_remove_student_success(self, open_offer, user):
        """
        Critério: Classes de Equivalência (CE)
        Partição: CE1 (Válida - aluno matriculado)
        Resultado Esperado: Matrícula deletada com sucesso
        """
        student = StudentFactory(course=open_offer.course)
        enrollment = open_offer.add_student(student, user)
        enrollment_id = enrollment.id
        
        assert Enrollment.objects.filter(id=enrollment_id).exists()
        
        open_offer.remove_student(student)
        
        assert not Enrollment.objects.filter(id=enrollment_id).exists()
        
        assert student not in [e.student for e in open_offer.enrollments.all()]

    def test_remove_nonexistent_student_fails(self, open_offer):
        """
        Critério: Classes de Equivalência (CE)
        Partição: CE2 (Inválida - aluno não matriculado)
        Resultado Esperado: ValidationError - aluno não está na oferta
        """
        student = StudentFactory(course=open_offer.course)
        
        assert not Enrollment.objects.filter(
            offer=open_offer,
            student=student
        ).exists()
        
        with pytest.raises(ValidationError) as exc_info:
            open_offer.remove_student(student)
        
        error_message = str(exc_info.value)
        assert "não encontrado" in error_message.lower() or "not found" in error_message.lower() or "não matriculado" in error_message.lower()

    def test_remove_student_deletes_associated_pei(self, open_offer, user):
        """
        Critério: Classes de Equivalência (CE)
        Partição: CE3 (aluno com PEI associado)
        Resultado Esperado: Remove enrollment E deleta PEI associado (cascata)

        IMPORTANTE: Este teste verifica deleção em cascata!
        Quando uma matrícula é deletada, todos os PEIs associados devem
        ser deletados automaticamente.
        """
        student = StudentFactory(course=open_offer.course)
        enrollment = open_offer.add_student(student, user)
        enrollment_id = enrollment.id
        
        pei = Pei.objects.create(
            enrollment=enrollment,
            status=Pei.PeiStatus.PENDING,
            created_by=user,
            updated_by=user,
        )
        pei_id = pei.id
        
        assert Enrollment.objects.filter(id=enrollment_id).exists()
        assert Pei.objects.filter(id=pei_id).exists()
        
        assert pei.enrollment == enrollment
        
        open_offer.remove_student(student)
        
        assert not Enrollment.objects.filter(id=enrollment_id).exists()
        
        assert not Pei.objects.filter(id=pei_id).exists()
        
        assert Pei.objects.filter(enrollment_id=enrollment_id).count() == 0


# ============================================================================
# TESTES ADICIONAIS (Casos Extremos)
# ============================================================================


class TestOfferStudentManagementEdgeCases:
    """
    Casos extremos e cenários adicionais.
    Estes testes garantem robustez do sistema.
    """

    def test_available_students_excludes_enrolled_students(self, open_offer, user):
        """
        Critério: Classes de Equivalência (CE)
        Cenário: Verificar que available_students() filtra corretamente
        Resultado Esperado: Estudantes já matriculados não aparecem
        """
        student1 = StudentFactory(course=open_offer.course)
        student2 = StudentFactory(course=open_offer.course)
        
        open_offer.add_student(student1, user)
        
        available = open_offer.available_students()
        
        assert student1 not in available
        
        assert student2 in available

    def test_student_count_updates_correctly(self, open_offer, user):
        """
        Critério: Análise de Valor Limite (VL)
        Cenário: Verificar contagem ao adicionar/remover
        Resultado Esperado: Contador sempre reflete estado atual
        """
        assert open_offer.student_count() == 0
        
        student1 = StudentFactory(course=open_offer.course)
        open_offer.add_student(student1, user)
        assert open_offer.student_count() == 1
        
        student2 = StudentFactory(course=open_offer.course)
        open_offer.add_student(student2, user)
        assert open_offer.student_count() == 2
        
        open_offer.remove_student(student1)
        assert open_offer.student_count() == 1
        
        open_offer.remove_student(student2)
        assert open_offer.student_count() == 0

    def test_remove_student_with_multiple_peis(self, open_offer, user):
        """
        Critério: Classes de Equivalência (CE)
        Cenário: Estudante com múltiplos PEIs
        Resultado Esperado: TODOS os PEIs são deletados
        """
        student = StudentFactory(course=open_offer.course)
        enrollment = open_offer.add_student(student, user)
        
        pei1 = Pei.objects.create(
            enrollment=enrollment,
            status=Pei.PeiStatus.PENDING,
            created_by=user,
            updated_by=user,
        )
        pei2 = Pei.objects.create(
            enrollment=enrollment,
            status=Pei.PeiStatus.APPROVED,
            created_by=user,
            updated_by=user,
        )
        
        pei1_id = pei1.id
        pei2_id = pei2.id
        
        assert Pei.objects.filter(id=pei1_id).exists()
        assert Pei.objects.filter(id=pei2_id).exists()
        
        open_offer.remove_student(student)
        
        assert not Pei.objects.filter(id=pei1_id).exists()
        assert not Pei.objects.filter(id=pei2_id).exists()

