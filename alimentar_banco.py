from retriever import adicionar_contexto_manual

def alimentar_banco_inicial():
    """Alimenta o banco com conhecimentos iniciais sobre carreira"""
    
    print("🔄 Alimentando banco Qdrant com conhecimentos de carreira...")
    
    # Networking
    contextos_networking = [
        "Networking eficaz envolve construir relacionamentos genuínos, não apenas coletar contatos. Seja útil para outros, compartilhe conhecimento e mantenha contato regular com sua rede profissional.",
        "Use plataformas como LinkedIn estrategicamente: otimize seu perfil, compartilhe conteúdo relevante e engaje com posts de outros profissionais da sua área de interesse.",
        "Participe de eventos presenciais e virtuais da sua área. Prepare um elevator pitch de 30 segundos sobre você e sempre tenha cartões de visita ou perfil digital pronto para compartilhar.",
        "Networking não é sobre pedir favores, mas sobre oferecer valor. Ajude outros profissionais, faça conexões entre pessoas e compartilhe oportunidades relevantes."
    ]
    
    # Entrevistas
    contextos_entrevista = [
        "Prepare-se para entrevistas praticando respostas para perguntas comuns, pesquisando sobre a empresa e preparando perguntas inteligentes para fazer ao entrevistador.",
        "Durante a entrevista, use a técnica STAR (Situação, Tarefa, Ação, Resultado) para estruturar suas respostas e demonstrar suas competências com exemplos concretos.",
        "Pesquise sobre a cultura da empresa, missão, valores e projetos recentes. Isso demonstra interesse genuíno e prepara você para fazer perguntas relevantes.",
        "Prepare exemplos específicos de suas conquistas profissionais com métricas quantificáveis sempre que possível. Numbers impressionam mais que descrições vagas."
    ]
    
    # Transição de carreira
    contextos_transicao = [
        "Para fazer uma transição de carreira para tecnologia, é essencial identificar suas habilidades transferíveis e investir em aprendizado contínuo. Comece com cursos online em plataformas como Coursera, Udemy ou freeCodeCamp.",
        "Networking é fundamental na transição para tech. Participe de meetups, eventos de tecnologia e conecte-se com profissionais no LinkedIn. Considere também contribuir para projetos open source para demonstrar suas habilidades.",
        "Crie um plano de transição com metas claras e prazos realistas. Considere começar com projetos paralelos ou freelances para ganhar experiência prática antes de fazer a mudança completa.",
        "Identifique mentores na área desejada e busque conversas informacionais. Muitos profissionais estão dispostos a compartilhar experiências e dar conselhos sobre transições de carreira."
    ]
    
    # Tendências do mercado
    contextos_tendencias = [
        "As principais tendências do mercado de trabalho incluem trabalho remoto, inteligência artificial, sustentabilidade, habilidades digitais e soft skills como adaptabilidade e inteligência emocional.",
        "Profissões emergentes incluem especialistas em IA, analistas de dados, desenvolvedores de sustentabilidade e profissionais de experiência do usuário (UX/UI).",
        "O futuro do trabalho valoriza lifelong learning. Profissionais que se mantêm atualizados e adaptáveis têm mais chances de sucesso em um mercado em constante mudança.",
        "Soft skills como comunicação, liderança e pensamento crítico são cada vez mais valorizadas, mesmo em áreas técnicas. A combinação de hard e soft skills é o diferencial competitivo."
    ]
    
    # Adiciona todos os contextos
    total_adicionados = 0
    
    for contexto in contextos_networking:
        if adicionar_contexto_manual(contexto, ["networking", "relacionamentos", "linkedin"]):
            total_adicionados += 1
    
    for contexto in contextos_entrevista:
        if adicionar_contexto_manual(contexto, ["entrevista", "preparação", "star"]):
            total_adicionados += 1
    
    for contexto in contextos_transicao:
        if adicionar_contexto_manual(contexto, ["transição", "carreira", "tecnologia"]):
            total_adicionados += 1
    
    for contexto in contextos_tendencias:
        if adicionar_contexto_manual(contexto, ["tendências", "mercado", "futuro"]):
            total_adicionados += 1
    
    print(f"✅ Banco alimentado com {total_adicionados} contextos sobre carreira!")
    print("🎯 Agora o sistema está pronto para responder perguntas baseadas no Qdrant.")

if __name__ == "__main__":
    alimentar_banco_inicial() 