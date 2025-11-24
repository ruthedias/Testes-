Planejamento de Testes – Sistema Acadêmico

Data: 2025-11-23
Arquivos analisados: test_01_enrollment_validation.py, test_02_offer_management.py
Abordagem de teste: Classes de Equivalência (CE) e Análise de Valores Limite (VL)

1. Objetivo

Este documento descreve o planejamento de testes para validar regras de negócio dos módulos de Matrícula (Enrollment) e Gestão de Ofertas (Offer). O objetivo é verificar que os dados de notas e faltas estão corretos e que as operações de matrícula e remoção de alunos funcionam conforme esperado.

2. Módulo de Matrícula

O teste test_01_enrollment_validation.py foca na validação de entradas numéricas, utilizando Classes de Equivalência e Valores Limite para cobrir diferentes cenários de dados.

2.1 Validação da Nota (grade1)

Regra: Notas devem ser números entre 0 e 100.

Cenário	Tipo	Valor	Resultado Esperado
Nota menor que 0	Inválida	-0.01	Erro de validação
Nota mínima	Válida	0	Aceito
Nota acima do mínimo	Válida	0.01	Aceito
Nota intermediária	Válida	50	Aceito
Nota próxima do máximo	Válida	99.99	Aceito
Nota máxima	Válida	100	Aceito
Nota acima de 100	Inválida	100.01	Erro de validação
Nota muito negativa	Inválida	-50	Erro de validação
Nota muito alta	Inválida	150	Erro de validação
2.2 Validação de Faltas (absences)

Regra: Faltas devem ser números inteiros não negativos.

Cenário	Tipo	Valor	Resultado Esperado
Zero faltas	Válida	0	Aceito
Poucas faltas	Válida	1	Aceito
Número representativo	Válida	10	Aceito
Faltas negativas	Inválida	-1	Erro de validação
Valor negativo maior	Inválida	-10	Erro de validação
3. Módulo de Gestão de Ofertas

O teste test_02_offer_management.py avalia a adição e remoção de alunos em ofertas, garantindo que apenas operações válidas sejam permitidas.

3.1 Adicionar Aluno à Oferta

Regras:

Oferta deve estar ABERTA.

Aluno não pode estar matriculado previamente.

O registro de matrícula deve registrar o usuário responsável.

Cenário	Condição	Resultado Esperado
Aluno novo em oferta aberta	Oferta aberta, aluno não matriculado	Matrícula criada com auditoria correta
Oferta fechada	Oferta fechada	Lança erro de validação
Aluno já matriculado	Oferta aberta, aluno matriculado	Lança erro de validação
3.2 Remover Aluno da Oferta

Regras:

Aluno deve estar matriculado.

A exclusão deve remover também todos os PEIs associados (deleção em cascata).

Cenário	Condição	Resultado Esperado
Remoção válida	Aluno matriculado	Matrícula removida
Aluno não matriculado	Aluno não existe	Lança erro de validação
Remoção com PEIs	Aluno com PEIs	Matrícula e todos os PEIs removidos
3.3 Casos Extras

Alunos disponíveis: Verificar se a lista exclui alunos já matriculados.

Contagem de alunos: Conferir se o contador reflete corretamente adições e remoções.

Remoção múltiplos PEIs: Garantir que todos os PEIs vinculados sejam deletados, não apenas um.

4. Módulo de PEI (Inferido)

Embora não haja testes explícitos, a remoção de matrícula sugere que o sistema gerencia o status de PEIs:

CE Pendente: PEI recém-criado.

CE Aprovado: PEI ativo.

CE Concluído/Rejeitado: PEI finalizado.

Objetivo de teste: garantir que a alteração de status siga regras de fluxo (ex: PENDING → APPROVED permitido, APPROVED → PENDING proibido) e que apenas usuários autorizados possam executar mudanças.