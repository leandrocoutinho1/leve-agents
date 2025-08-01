from crewai import Task

def criar_task_consulta_carreira(question: str, contexto: str) -> Task:
    return Task(
        description=f"""ANALISE A PERGUNTA: "{question}"

CONTEXTO: {contexto}

REGRA: Se a pergunta NÃO for sobre carreiras, trabalho, emprego ou desenvolvimento profissional, responda EXATAMENTE:
"Eu só posso ajudar com questões relacionadas a carreiras profissionais."

Se for sobre carreiras, responda com 2-3 frases práticas em português.

RESPOSTA:""",
        expected_output="Resposta sobre carreiras OU 'Eu só posso ajudar com questões relacionadas a carreiras profissionais.'"
    )

def criar_task_simples(question: str) -> Task:
    return Task(
        description=f"""ANALISE: "{question}" é sobre carreiras/trabalho?

Se NÃO for sobre carreiras, responda EXATAMENTE: "Eu só posso ajudar com questões relacionadas a carreiras profissionais."

Se for sobre carreiras, dê 2-3 dicas práticas em português.""",
        expected_output="Resposta sobre carreiras OU 'Eu só posso ajudar com questões relacionadas a carreiras profissionais.'"
    ) 