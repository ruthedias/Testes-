import pytest
from django.core.exceptions import ValidationError
from tests.factories import EnrollmentFactory

pytestmark = pytest.mark.django_db




# ============================================================================
# TESTES: Validação de Notas (grade)
# ============================================================================


class TestEnrollmentGradeValidation:
    """
    Testes para validação do campo grade (notas).
    Aplica Classes de Equivalência (CE) e Análise de Valor Limite (VL).
    """

    # ========================================================================
    # TESTES DE VALOR LIMITE - LIMITE MÍNIMO (0)
    # ========================================================================

    def test_grade_invalid_below_minimum(self):
        """
        Critério: Análise de Valor Limite (VL)
        Partição: CE1 (Inválida - negativo)
        Valor: -0.01 (logo abaixo do mínimo)
        Resultado Esperado: ValidationError
        """
        enrollment = EnrollmentFactory.build(grade1=-0.01)
        
        with pytest.raises(ValidationError) as exc_info:
            enrollment.full_clean()
        
        # Verifica que o erro é no campo grade1
        assert 'grade1' in exc_info.value.message_dict

    def test_grade_valid_at_minimum_boundary(self):
        """
        Critério: Análise de Valor Limite (VL)
        Partição: CE2 (Válida)
        Valor: 0 (exatamente no limite mínimo)
        Resultado Esperado: Nota aceita
        """
        enrollment = EnrollmentFactory.build(grade1=0)
        
        # Não deve lançar exceção
        enrollment.full_clean()
        enrollment.save()
        
        assert enrollment.grade1 == 0
        assert enrollment.pk is not None

    def test_grade_valid_above_minimum(self):
        """
        Critério: Análise de Valor Limite (VL)
        Partição: CE2 (Válida)
        Valor: 0.01 (logo acima do mínimo)
        Resultado Esperado: Nota aceita
        """
        enrollment = EnrollmentFactory.build(grade1=0.01)
        
        enrollment.full_clean()
        enrollment.save()
        
        assert enrollment.grade1 == 0.01
        assert enrollment.pk is not None

    # ========================================================================
    # TESTES DE VALOR LIMITE - LIMITE MÁXIMO (100)
    # ========================================================================

    def test_grade_valid_below_maximum(self):
        """
        Critério: Análise de Valor Limite (VL)
        Partição: CE2 (Válida)
        Valor: 99.99 (logo abaixo do máximo)
        Resultado Esperado: Nota aceita
        """
        enrollment = EnrollmentFactory.build(grade1=99.99)
        
        enrollment.full_clean()
        enrollment.save()
        
        assert enrollment.grade1 == 99.99
        assert enrollment.pk is not None

    def test_grade_valid_at_maximum_boundary(self):
        """
        Critério: Análise de Valor Limite (VL)
        Partição: CE2 (Válida)
        Valor: 100 (exatamente no limite máximo)
        Resultado Esperado: Nota aceita
        """
        enrollment = EnrollmentFactory.build(grade1=100)
        
        enrollment.full_clean()
        enrollment.save()
        
        assert enrollment.grade1 == 100
        assert enrollment.pk is not None

    def test_grade_invalid_above_maximum(self):
        """
        Critério: Análise de Valor Limite (VL)
        Partição: CE3 (Inválida - acima do máximo)
        Valor: 100.01 (logo acima do máximo)
        Resultado Esperado: ValidationError
        """
        enrollment = EnrollmentFactory.build(grade1=100.01)
        
        with pytest.raises(ValidationError) as exc_info:
            enrollment.full_clean()
        
        assert 'grade1' in exc_info.value.message_dict

    # ========================================================================
    # TESTES DE CLASSES DE EQUIVALÊNCIA
    # ========================================================================

    def test_grade_invalid_negative_value(self):
        """
        Critério: Classes de Equivalência (CE)
        Partição: CE1 (Inválida)
        Valor: -50 (valor negativo representativo)
        Resultado Esperado: ValidationError
        """
        enrollment = EnrollmentFactory.build(grade1=-50)
        
        with pytest.raises(ValidationError) as exc_info:
            enrollment.full_clean()
        
        assert 'grade1' in exc_info.value.message_dict

    def test_grade_valid_middle_range(self):
        """
        Critério: Classes de Equivalência (CE)
        Partição: CE2 (Válida)
        Valor: 50 (valor no meio do intervalo válido)
        Resultado Esperado: Nota aceita
        """
        enrollment = EnrollmentFactory.build(grade1=50)
        
        enrollment.full_clean()
        enrollment.save()
        
        assert enrollment.grade1 == 50
        assert enrollment.pk is not None

    def test_grade_invalid_above_range(self):
        """
        Critério: Classes de Equivalência (CE)
        Partição: CE3 (Inválida)
        Valor: 150 (valor muito acima do máximo)
        Resultado Esperado: ValidationError
        """
        enrollment = EnrollmentFactory.build(grade1=150)
        
        with pytest.raises(ValidationError) as exc_info:
            enrollment.full_clean()
        
        assert 'grade1' in exc_info.value.message_dict


# ============================================================================
# TESTES: Validação de Faltas (absences)
# ============================================================================


class TestEnrollmentAbsencesValidation:
    """
    Testes para validação do campo absences (faltas).
    Aplica Classes de Equivalência (CE) e Análise de Valor Limite (VL).
    """

    # ========================================================================
    # TESTES DE VALOR LIMITE - LIMITE MÍNIMO (0)
    # ========================================================================

    def test_absences_valid_zero(self):
        """
        Critério: Análise de Valor Limite (VL)
        Partição: CE2 (Válida - zero)
        Valor: 0 (limite mínimo)
        Resultado Esperado: Faltas aceitas
        """
        enrollment = EnrollmentFactory.build(absences=0)
        
        enrollment.full_clean()
        enrollment.save()
        
        assert enrollment.absences == 0
        assert enrollment.pk is not None

    def test_absences_valid_one(self):
        """
        Critério: Análise de Valor Limite (VL)
        Partição: CE3 (Válida - positivo)
        Valor: 1 (logo acima do mínimo)
        Resultado Esperado: Faltas aceitas
        """
        enrollment = EnrollmentFactory.build(absences=1)
        
        enrollment.full_clean()
        enrollment.save()
        
        assert enrollment.absences == 1
        assert enrollment.pk is not None

    # ========================================================================
    # TESTES DE CLASSES DE EQUIVALÊNCIA
    # ========================================================================

    def test_absences_valid_positive_value(self):
        """
        Critério: Classes de Equivalência (CE)
        Partição: CE3 (Válida)
        Valor: 10 (valor positivo representativo)
        Resultado Esperado: Faltas aceitas
        """
        enrollment = EnrollmentFactory.build(absences=10)
        
        enrollment.full_clean()
        enrollment.save()
        
        assert enrollment.absences == 10
        assert enrollment.pk is not None

    def test_absences_invalid_negative(self):
        """
        Critério: Análise de Valor Limite (VL)
        Partição: CE1 (Inválida - negativo)
        Valor: -1 (logo abaixo do mínimo)
        Resultado Esperado: ValidationError
        """
        enrollment = EnrollmentFactory.build(absences=-1)
        
        with pytest.raises(ValidationError) as exc_info:
            enrollment.full_clean()
        
        # Verifica que o erro é no campo absences
        assert 'absences' in exc_info.value.message_dict

    def test_absences_invalid_negative_value(self):
        """
        Critério: Classes de Equivalência (CE)
        Partição: CE1 (Inválida)
        Valor: -10 (valor negativo representativo)
        Resultado Esperado: ValidationError
        """
        enrollment = EnrollmentFactory.build(absences=-10)
        
        with pytest.raises(ValidationError) as exc_info:
            enrollment.full_clean()
        
        assert 'absences' in exc_info.value.message_dict

