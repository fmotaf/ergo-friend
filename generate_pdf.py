"""Script para gerar o documento técnico em PDF (RelatorioTecnico_Entrega2.pdf) usando ReportLab."""

import os
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.pdfgen import canvas


class NumberedCanvas(canvas.Canvas):
    """Canvas customizado para numerar páginas e adicionar cabeçalho acadêmico."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_header_footer(num_pages)
            super().showPage()
        super().save()

    def draw_header_footer(self, page_count):
        if self._pageNumber > 1:
            self.saveState()
            self.setFont("Helvetica", 8)
            self.setFillColor(colors.HexColor("#555555"))
            # Cabeçalho
            self.drawString(54, 800, "UNIFACS | Projeto A3 — Estruturas Matemáticas e Computação Gráfica")
            self.drawRightString(541, 800, "Ergo-Friend: Monitor de Ergonomia")
            self.setStrokeColor(colors.HexColor("#D0D0D0"))
            self.setLineWidth(0.5)
            self.line(54, 794, 541, 794)

            # Rodapé
            self.drawString(54, 40, "Documento Técnico de Engenharia — Entrega 2")
            self.drawRightString(541, 40, f"Página {self._pageNumber} de {page_count}")
            self.line(54, 48, 541, 48)
            self.restoreState()


def build_pdf(filename="RelatorioTecnico_Entrega2.pdf"):
    doc = SimpleDocTemplate(
        filename,
        pagesize=A4,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54,
    )

    styles = getSampleStyleSheet()

    # Estilos customizados
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=22,
        leading=26,
        textColor=colors.HexColor("#0A2540"),
        alignment=1, # Centralizado
    )

    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=12,
        leading=16,
        textColor=colors.HexColor("#333333"),
        alignment=1,
    )

    h1_style = ParagraphStyle(
        'SectionH1',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=13,
        leading=17,
        textColor=colors.HexColor("#0A2540"),
        spaceBefore=14,
        spaceAfter=6,
        keepWithNext=True,
    )

    h2_style = ParagraphStyle(
        'SectionH2',
        parent=styles['Heading3'],
        fontName='Helvetica-Bold',
        fontSize=10.5,
        leading=14,
        textColor=colors.HexColor("#1A3A5A"),
        spaceBefore=14,
        spaceAfter=8,
        keepWithNext=True,
    )

    body_style = ParagraphStyle(
        'Body',
        parent=styles['BodyText'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=13.5,
        textColor=colors.HexColor("#222222"),
        spaceAfter=6,
        alignment=4, # Justificado
    )

    code_style = ParagraphStyle(
        'CodeStyle',
        parent=styles['Code'],
        fontName='Courier',
        fontSize=7.8,
        leading=10.5,
        textColor=colors.HexColor("#1E1E1E"),
        backColor=colors.HexColor("#F5F6F8"),
        borderColor=colors.HexColor("#D8DCE3"),
        borderWidth=0.5,
        borderPadding=8,
        spaceBefore=6,
        spaceAfter=12,
    )

    story = []

    # =========================================================================
    # CAPA ACADÊMICA
    # =========================================================================
    story.append(Spacer(1, 40))
    story.append(Paragraph("UNIVERSIDADE SALVADOR — UNIFACS", subtitle_style))
    story.append(Paragraph("CURSO DE CIÊNCIA DA COMPUTAÇÃO", subtitle_style))
    story.append(Paragraph("PROJETO A3 — ESTRUTURAS MATEMÁTICAS E COMPUTAÇÃO GRÁFICA", subtitle_style))
    story.append(Spacer(1, 80))

    story.append(Paragraph("ERGO-FRIEND", title_style))
    story.append(Spacer(1, 8))
    story.append(Paragraph("Sistema de Visão Computacional para Monitoramento Postural via Webcam", subtitle_style))
    story.append(Spacer(1, 6))
    story.append(Paragraph("<b>Documento Técnico Detalhado de Engenharia — Entrega 2</b>", subtitle_style))
    story.append(Spacer(1, 90))

    story.append(Paragraph("<b>Equipe de Alunos:</b>", subtitle_style))
    story.append(Paragraph("Bruno Melo<br/>Fernando Mota<br/>Lucas Lopes Albino", subtitle_style))
    story.append(Spacer(1, 20))

    story.append(Paragraph("<b>Professores Orientadores:</b>", subtitle_style))
    story.append(Paragraph("Prof. Alberlan Lopes, Prof. Inácio Borges, Prof. Norberto Maciel", subtitle_style))
    story.append(Spacer(1, 90))

    story.append(Paragraph("Feira de Santana — BA<br/>2026", subtitle_style))
    story.append(PageBreak())

    # =========================================================================
    # RESUMO
    # =========================================================================
    story.append(Paragraph("RESUMO", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#0A2540"), spaceAfter=8))
    resumo_text = (
        "Este documento técnico apresenta a especificação detalhada de engenharia, arquitetura e modelagem algorítmica "
        "do projeto <b>Ergo-Friend</b>, uma aplicação desktop desenvolvida em Python para monitoramento ergonômico contínuo "
        "em tempo real via webcam. O sistema integra técnicas de processamento digital de imagens, inferência de estimativa "
        "de pose corporal (BlazePose / MediaPipe Tasks), formulações rigorosas de álgebra linear (produtos escalares com vertical "
        "compensada, funções de arco tangente orientadas e transformações homogêneas no plano SE(2)) e relações de recorrência "
        "linear para atenuação temporal de ruídos. São apresentados os diagramas de blocos da arquitetura, a modelagem formal do "
        "pipeline de captura e tratamento visual, o pseudocódigo completo dos quatro algoritmos centrais e a especificação técnica "
        "de todas as bibliotecas de software utilizadas no protótipo funcional."
    )
    story.append(Paragraph(resumo_text, body_style))
    story.append(Paragraph("<b>Palavras-chave:</b> Visão Computacional, Estimativa de Pose, Álgebra Linear, Relações de Recorrência, CustomTkinter, Ergonomia.", body_style))
    story.append(Spacer(1, 10))

    # =========================================================================
    # 1. INTRODUÇÃO
    # =========================================================================
    story.append(Paragraph("1. Introdução e Justificativa de Engenharia", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#0A2540"), spaceAfter=8))
    p1 = (
        "A alta incidência de afecções osteomusculares e dor cervical crônica em profissionais sedentários de escritório "
        "e regime de home office representa um problema expressivo de saúde pública e medicina do trabalho. "
        "Posturas inadequadas mantidas por períodos prolongados, especialmente a projeção anterior da cabeça "
        "(<i>forward head posture</i>), elevação ou assimetria dos ombros e encurtamento da distância até o monitor, "
        "são os principais fatores desencadeantes de LER/DORT (Lesões por Esforços Repetitivos / Distúrbios Osteomusculares "
        "Relacionados ao Trabalho)."
    )
    story.append(Paragraph(p1, body_style))

    p2 = (
        "O <b>Ergo-Friend</b> foi concebido como uma solução preventiva de computação aplicada e baixo custo: "
        "sem demandar hardware biométrico especializado, o sistema processa o fluxo de vídeo da própria webcam "
        "convencional integrada ao notebook ou desktop a 30 quadros por segundo (FPS). O software calcula desvios angulares, "
        "amortece oscilações espúrias por relações de recorrência matemática e gerencia um temporizador de tolerância com "
        "histerese de 30 segundos, notificando o usuário visual e sonoramente sem comprometer seu fluxo de trabalho."
    )
    story.append(Paragraph(p2, body_style))
    story.append(Spacer(1, 10))

    # =========================================================================
    # 2. DIAGRAMA DE ARQUITETURA
    # =========================================================================
    story.append(Paragraph("2. Diagrama de Arquitetura do Sistema", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#0A2540"), spaceAfter=8))
    p_arq = (
        "A arquitetura do software é concebida sob o princípio da Separação de Responsabilidades (SoC), "
        "estruturada em cinco camadas desacopladas que operam de forma síncrona e assíncrona:"
    )
    story.append(Paragraph(p_arq, body_style))

    # Tabela visual representando a Arquitetura em camadas
    arch_data = [
        [Paragraph("<b>Camada</b>", body_style), Paragraph("<b>Módulo no Código</b>", body_style), Paragraph("<b>Responsabilidade e Fluxo de Dados</b>", body_style)],
        [Paragraph("<b>1. Entrada e Vídeo</b>", body_style), Paragraph("<code>OpenCV Stream</code>", body_style), Paragraph("Captura de frames brutos BGR em 30 FPS diretamente do driver da webcam.", body_style)],
        [Paragraph("<b>2. Visão Computacional</b>", body_style), Paragraph("<code>vision/pose_detector.py</code>", body_style), Paragraph("Conversão BGR para sRGB, inferência MediaPipe Tasks PoseLandmarker e extração dos 33 landmarks normalizados.", body_style)],
        [Paragraph("<b>3. Núcleo Matemático</b>", body_style), Paragraph("<code>core/math_model.py</code>", body_style), Paragraph("Vetores espaciais, produto escalar com vertical ascendente (0, -1), atan2, transformações afins SE(2) e filtro de recorrência EMA.", body_style)],
        [Paragraph("<b>4. Análise Ergonômica</b>", body_style), Paragraph("<code>analysis/posture_analyzer.py</code>", body_style), Paragraph("Tara de postura neutra (tecla C), cálculo de desvios relativos, temporizador de 30s e controle de histerese.", body_style)],
        [Paragraph("<b>5. Interface & Alertas</b>", body_style), Paragraph("<code>gui/</code> & <code>alerts/</code>", body_style), Paragraph("UI em CustomTkinter inspirada no macOS (cards, barra de progresso, botões pílula) e alertas sonoros assíncronos não-bloqueantes.", body_style)],
    ]
    t_arch = Table(arch_data, colWidths=[110, 130, 245])
    t_arch.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#EAEFF5")),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#C0CAD5")),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(t_arch)
    story.append(Spacer(1, 14))

    # =========================================================================
    # 3. PIPELINE DE CAPTURA E PROCESSAMENTO DE IMAGEM
    # =========================================================================
    story.append(Paragraph("3. Modelagem do Pipeline de Captura e Processamento de Imagens", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#0A2540"), spaceAfter=8))
    p_pipe = (
        "O pipeline visual opera continuamente a 30 FPS seguindo um fluxo estrito de 7 etapas determinísticas:"
    )
    story.append(Paragraph(p_pipe, body_style))

    pipe_data = [
        [Paragraph("<b>Etapa</b>", body_style), Paragraph("<b>Operação</b>", body_style), Paragraph("<b>Fundamentação Técnica e Justificativa</b>", body_style)],
        [Paragraph("1", body_style), Paragraph("Aquisição do Frame", body_style), Paragraph("Captura de matriz bidimensional (640x480) via <code>cv2.VideoCapture</code>.", body_style)],
        [Paragraph("2", body_style), Paragraph("Flip Horizontal", body_style), Paragraph("Espelhamento (<code>cv2.flip(frame, 1)</code>) para comportamento de espelho natural para o usuário.", body_style)],
        [Paragraph("3", body_style), Paragraph("Conversão BGR &rarr; sRGB", body_style), Paragraph("Adequação do padrão OpenCV (BGR) para o padrão de cores sRGB do modelo convolucional.", body_style)],
        [Paragraph("4", body_style), Paragraph("Inferência BlazePose", body_style), Paragraph("Execução do <code>PoseLandmarker</code> extraindo 33 pontos-chave com topologia articular.", body_style)],
        [Paragraph("5", body_style), Paragraph("Extração de Landmarks", body_style), Paragraph("Isolamento dos nós essenciais: Nariz (0), Orelhas (7, 8), Ombros (11, 12).", body_style)],
        [Paragraph("6", body_style), Paragraph("Overlay Esquelético (HUD)", body_style), Paragraph("Desenho vetorial de retas e círculos com antialiasing e cor dinâmica (Verde/Âmbar/Vermelho).", body_style)],
        [Paragraph("7", body_style), Paragraph("Conversão ImageTk & Blit", body_style), Paragraph("Transformação da matriz RGB em <code>PhotoImage</code> exibida no container da UI CustomTkinter.", body_style)],
    ]
    t_pipe = Table(pipe_data, colWidths=[40, 130, 315])
    t_pipe.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#EAEFF5")),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#C0CAD5")),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
    ]))
    story.append(t_pipe)
    story.append(Spacer(1, 10))

    p_eixo = (
        "<b>Compensação Cartesiana e Vetor de Referência:</b> Na convenção usual de telas e imagens, o eixo Y aponta para baixo, "
        "sendo a vertical descendente descrita pelo vetor unitário <b>u<sub>v</sub><sup>desc</sup> = (0, 1)<sup>T</sup></b>. "
        "No cálculo ergonômico, considerando o vetor do pescoço apontando dos ombros ao nariz (direção ascendente v<sub>n</sub> = p<sub>0</sub> - m<sub>s</sub>), "
        "a coordenada vertical do nariz é menor que a dos ombros (y<sub>nariz</sub> &lt; y<sub>ombros</sub>), gerando componente vertical negativa (v<sub>n,y</sub> &lt; 0). "
        "Para obter correspondência trigonométrica direta, adota-se o vetor unitário vertical ascendente <b>u<sub>v</sub> = (0, -1)<sup>T</sup></b>, "
        "assegurando que o produto escalar v<sub>n</sub> &middot; u<sub>v</sub> resulte em &theta; = 0.0&deg; quando a cabeça está perfeitamente ereta."
    )
    story.append(Paragraph(p_eixo, body_style))
    story.append(PageBreak())

    # =========================================================================
    # 4. PSEUDOCÓDIGO DOS ALGORITMOS CENTRAIS
    # =========================================================================
    story.append(Paragraph("4. Pseudocódigo dos Algoritmos Centrais", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#0A2540"), spaceAfter=8))

    story.append(Paragraph("4.1. Algoritmo 1: Cálculo Trigonométrico de Ângulos (Álgebra Linear)", h2_style))
    story.append(Spacer(1, 6))
    code_alg1 = """ALGORITMO: CalcularAngulosPosturais(p0, p7, p8, p11, p12)
ENTRADA: Landmarks normalizados [0, 1] de nariz, orelhas e ombros
SAÍDA: Ângulo do pescoço (theta), inclinação de ombros (phi), distância (d_s)

1. m_s  <- (p11 + p12) / 2                     // Ponto médio da cintura escapular
2. v_n  <- p0 - m_s                            // Vetor orientado do pescoço
3. v_s  <- p12 - p11                           // Vetor da linha dos ombros
4. d_s  <- sqrt((x12 - x11)^2 + (y12 - y11)^2) // Distância inter-ombros (norma euclidiana)
5. SE ||v_n|| == 0 ENTÃO:
6.    theta <- 0.0, theta_ori <- 0.0           // Tratamento de degenerescência geométrica
7. SENÃO:
8.    u_v <- [0.0, -1.0]^T                     // Vetor unitário vertical ascendente
9.    cos_theta <- (v_n . u_v) / ||v_n||
10.   cos_theta <- max(-1.0, min(1.0, cos_theta)) // Proteção float IEEE-754
11.   theta <- arccos(cos_theta) * (180 / PI)
12.   theta_ori <- atan2(v_n.x, -v_n.y) * (180 / PI)
13. FIM SE
14. phi <- atan2(v_s.y, v_s.x) * (180 / PI)     // Assimetria horizontal dos ombros
15. RETORNAR (theta, theta_ori, phi, d_s)"""
    story.append(Paragraph(code_alg1.replace('\n', '<br/>').replace(' ', '&nbsp;'), code_style))
    story.append(Spacer(1, 10))

    story.append(Paragraph("4.2. Algoritmo 2: Suavização por Relação de Recorrência Linear (Filtro EMA)", h2_style))
    story.append(Spacer(1, 6))
    code_alg2 = """ALGORITMO: AtualizarFiltroRecorrencia(theta_medido, theta_anterior, alpha)
ENTRADA: Valor angular medido theta_medido, estado anterior theta_anterior, fator alpha in (0, 1]
SAÍDA: Valor angular suavizado theta_n

1. SE theta_medido é NaN OU theta_medido é Infinito ENTÃO:
2.    RETORNAR theta_anterior                  // Descarta medição corrompida (anti-envenenamento)
3. FIM SE
4. SE theta_anterior é NULO ENTÃO:             // CASO BASE (n = 0)
5.    theta_0 <- theta_medido
6.    RETORNAR theta_0
7. SENÃO:                                       // PASSO DE RECORRÊNCIA LINEAR
8.    theta_n <- alpha * theta_medido + (1 - alpha) * theta_anterior
9.    RETORNAR theta_n
10. FIM SE"""
    story.append(Paragraph(code_alg2.replace('\n', '<br/>').replace(' ', '&nbsp;'), code_style))
    story.append(Spacer(1, 10))

    story.append(Paragraph("4.3. Algoritmo 3: Procedimento de Calibração Neutra (Baseline / Tara)", h2_style))
    story.append(Spacer(1, 6))
    code_alg3 = """ALGORITMO: CalibrarPosturaNeutra(amostras, K=30)
ENTRADA: Conjunto de K amostras estáticas [(theta_k, phi_k, d_k)] coletadas com usuário ereto
SAÍDA: Linha de base de referência (theta_ref, phi_ref, d_ref)

1. theta_ref <- (1 / K) * SOMA(theta_k)        // Média de repouso do pescoço
2. phi_ref   <- (1 / K) * SOMA(phi_k)          // Média de repouso dos ombros
3. d_ref     <- (1 / K) * SOMA(d_k)            // Distância normalizada de repouso
4. is_calibrated <- VERDADEIRO
5. timer_ma_postura <- 0.0                     // Reseta temporizador de tolerância
6. RETORNAR (theta_ref, phi_ref, d_ref)"""
    story.append(Paragraph(code_alg3.replace('\n', '<br/>').replace(' ', '&nbsp;'), code_style))
    story.append(Spacer(1, 10))

    story.append(Paragraph("4.4. Algoritmo 4: Máquina de Estados e Temporizador com Histerese de 30s", h2_style))
    story.append(Spacer(1, 6))
    code_alg4 = """ALGORITMO: AnalisarPosturaComHisterese(theta, phi, d, dt, T_acumulado, T_limite=30.0)
ENTRADA: Ângulos suavizados, referências de baseline, delta de tempo dt, tempo acumulado T
SAÍDA: Estado postural (GOOD, WARNING, BAD), tempo acumulado atualizado T

1. delta_theta <- abs(theta - theta_ref)
2. delta_phi   <- abs(phi - phi_ref)
3. ratio_d     <- d / d_ref
4. violacao <- (delta_theta > 15.0) OU (delta_phi > 8.0) OU (ratio_d > 1.25)
5. SE violacao É VERDADEIRO ENTÃO:
6.    T_acumulado <- T_acumulado + dt           // Acumula tempo de má postura
7. SENÃO:
8.    T_acumulado <- max(0.0, T_acumulado - (1.5 * dt)) // Esvaziamento suave por histerese
9. FIM SE
10. SE NÃO violacao ENTÃO:
11.    estado <- GOOD                           // Postura adequada (Verde)
12. SENÃO SE T_acumulado < T_limite ENTÃO:
13.    estado <- WARNING                        // Atenção dentro da tolerância (Âmbar)
14. SENÃO:
15.    estado <- BAD                            // Limiar ultrapassado: disparo de alarme (Vermelho)
16. FIM SE
17. RETORNAR (estado, T_acumulado)"""
    story.append(Paragraph(code_alg4.replace('\n', '<br/>').replace(' ', '&nbsp;'), code_style))
    story.append(Spacer(1, 14))

    # =========================================================================
    # 5. ESPECIFICAÇÃO DAS BIBLIOTECAS ADOTADAS
    # =========================================================================
    story.append(Paragraph("5. Especificação das Bibliotecas Adotadas", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#0A2540"), spaceAfter=8))

    libs_data = [
        [Paragraph("<b>Biblioteca</b>", body_style), Paragraph("<b>Versão</b>", body_style), Paragraph("<b>Função no Sistema e Justificativa de Engenharia</b>", body_style)],
        [Paragraph("<b>OpenCV</b><br/>(<code>opencv-python</code>)", body_style), Paragraph(">= 4.8.0", body_style), Paragraph("Aquisição do fluxo de vídeo em tempo real da webcam, conversões de cores BGR-RGB e primitivas vetoriais de renderização (linhas e nós articulares com antialiasing).", body_style)],
        [Paragraph("<b>MediaPipe</b><br/>(<code>mediapipe</code>)", body_style), Paragraph(">= 0.10.0", body_style), Paragraph("Framework de ML do Google com o modelo pré-treinado <i>PoseLandmarker</i> (BlazePose). Detecta 33 pontos corporais em tempo real em CPU sem necessidade de GPU dedicada.", body_style)],
        [Paragraph("<b>NumPy</b><br/>(<code>numpy</code>)", body_style), Paragraph(">= 1.24.0", body_style), Paragraph("Computação de álgebra linear de alta performance: vetores cartesianos, produtos escalares compensados, atan2 e transformações afins por matrizes homogêneas 3x3.", body_style)],
        [Paragraph("<b>CustomTkinter</b><br/>(<code>customtkinter</code>)", body_style), Paragraph(">= 5.2.0", body_style), Paragraph("Interface gráfica de usuário moderna construída com padrão visual do ecossistema macOS (cantos arredondados, paleta de cinzas nobre, botões pílula, cards e sliders táteis).", body_style)],
        [Paragraph("<b>Pillow</b><br/>(<code>PIL</code>)", body_style), Paragraph(">= 10.0.0", body_style), Paragraph("Ponte de conversão entre arrays NumPy e objetos <code>ImageTk.PhotoImage</code> consumíveis pelo CustomTkinter para renderização de vídeo.", body_style)],
        [Paragraph("<b>Threading / Winsound</b>", body_style), Paragraph("Nativo", body_style), Paragraph("Execução de alertas sonoros não-bloqueantes em thread desacoplada, assegurando que o loop gráfico de vídeo não sofra quedas de taxa de quadros (FPS).", body_style)],
        [Paragraph("<b>Pytest</b><br/>(<code>pytest, pytest-cov</code>)", body_style), Paragraph(">= 8.0.0", body_style), Paragraph("Suíte de 22 testes unitários automatizados validando 100% de cobertura no núcleo matemático formal e cobrindo edge cases extremos.", body_style)],
    ]
    t_libs = Table(libs_data, colWidths=[100, 60, 325])
    t_libs.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#EAEFF5")),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#C0CAD5")),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(t_libs)
    story.append(Spacer(1, 14))

    # =========================================================================
    # 6. VALIDAÇÃO EXPERIMENTAL E EDGE CASES
    # =========================================================================
    story.append(Paragraph("6. Validação Experimental e Testes de Edge Cases", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#0A2540"), spaceAfter=8))
    p_val = (
        "O núcleo do sistema foi submetido a 22 testes automatizados cobrindo condições normais e anomalias numéricas críticas:<br/>"
        "• <b>Degenerescência de Signed-Zero em atan2:</b> Pontos anatômicos sobrepostos (norma zero) avaliando para 0° em vez dos 180° resultantes do padrão IEEE-754 (+0.0, -0.0).<br/>"
        "• <b>Instabilidade Numérica de Ponto Flutuante em arccos:</b> Proteção com operador de clip contra valores como 1.0000000000000002 que gerariam NaN.<br/>"
        "• <b>Resiliência a Dados Corrompidos:</b> Descarte estrito de medições NaN ou Infinitas no filtro de recorrência (anti-envenenamento de estado).<br/>"
        "• <b>Propriedades Algébricas Formais SE(2):</b> Verificação de det(R) = 1.0, ortogonalidade R * R^T = I e rotação neutra de 360° idêntica à identidade.<br/>"
        "• <b>Atenuação de Ruído de Câmera:</b> Prova empírica de atenuação de oscilações de jitter de +/- 4 graus em torno da média estável."
    )
    story.append(Paragraph(p_val, body_style))
    story.append(Spacer(1, 10))

    # =========================================================================
    # 7. CONSIDERAÇÕES FINAIS E REFERÊNCIAS
    # =========================================================================
    story.append(Paragraph("7. Considerações Finais", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#0A2540"), spaceAfter=8))
    p_concl = (
        "Este documento técnico consolida os requisitos da Entrega 2 do Projeto A3 da UNIFACS. "
        "A modelagem matemática rigorosa, aliada a algoritmos estáveis e uma interface desktop reativa com controles estilo macOS, "
        "comprova que o <b>Ergo-Friend</b> constitui um artefato de engenharia viável, robusto e de alto impacto social "
        "para a promoção da ergonomia digital."
    )
    story.append(Paragraph(p_concl, body_style))
    story.append(Spacer(1, 14))

    story.append(Paragraph("Referências Bibliográficas", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#0A2540"), spaceAfter=8))
    refs = [
        "1. ANTON, Howard; RORRES, Chris. <b>Álgebra Linear com Aplicações</b>. 10. ed. Porto Alegre: Bookman, 2012.",
        "2. BAZREVAREV, Valentin et al. <b>BlazePose: On-device Real-time Body Pose Tracking</b>. In: <i>IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR) Workshops</i>, 2020. arXiv:2006.10204.",
        "3. BRASIL. Ministério da Saúde. Secretaria de Atenção à Saúde. <b>Dor relacionada ao trabalho: lesões por esforços repetitivos (LER) / distúrbios osteomusculares relacionados ao trabalho (DORT)</b>. Brasília: Ministério da Saúde, 2012.",
        "4. DUL, Jan; WEERDMEESTER, Bernard. <b>Ergonomia Prática</b>. 3. ed. São Paulo: Edgard Blücher, 2012.",
        "5. FRIGERI, Sandra R.; JR, Carlos Alberto C.; ROMANINI, Anicoli. <b>Computação Gráfica</b>. Porto Alegre: SAGAH, 2018.",
        "6. GONZALEZ, Rafael C.; WOODS, Richard E. <b>Processamento Digital de Imagens</b>. 3. ed. São Paulo: Pearson Prentice Hall, 2010.",
        "7. GOOGLE. <b>MediaPipe Pose Landmarker: Developer Documentation</b>. Google AI Edge, 2024. Disponível em: https://ai.google.dev/edge/mediapipe/solutions/vision/pose_landmarker.",
        "8. LUGARESI, Camillo et al. <b>MediaPipe: A Framework for Building Perception Pipelines</b>. arXiv preprint arXiv:1906.08172, 2019.",
        "9. MENEZES, Paulo Blauth. <b>Matemática Discreta para Computação e Informática</b>. 4. ed. Porto Alegre: Bookman, 2013.",
        "10. STEIN, Clifford S.; DRYSDALE, Robert L.; BOGART, Kenneth P. <b>Matemática Discreta para Ciência da Computação</b>. São Paulo: Pearson, 2013.",
    ]
    for r in refs:
        story.append(Paragraph(r, body_style))

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"[PDF Generator] Documento '{filename}' gerado com sucesso!")


if __name__ == "__main__":
    build_pdf()

