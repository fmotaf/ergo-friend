"""Gerador da Apresentação Oral (Entregável 4) — Ergo-Friend (UNIFACS Projeto A3).

Produz slides em formato PDF widescreen 16:9 (960 x 540 pt) com design editorial
minimalista, diagramas vetoriais nativos e gráfico da relação de recorrência EMA.

Uso:
    .venv\\Scripts\\python.exe generate_slides.py
    .venv\\Scripts\\python.exe generate_slides.py --video-url "URL_PRIVADA" --output Apresentacao_A3_Entrega.pdf
"""

import argparse
import math
import os
from typing import Optional
from reportlab.lib import colors
from reportlab.pdfgen import canvas


# Dimensões Widescreen 16:9 (960 x 540 pt)
W, H = 960, 540
MARGIN_X = 56
TOTAL_SLIDES = 10

# Paleta editorial limpa e sóbria
BG_COLOR = colors.HexColor("#FAFAFA")
TEXT_MAIN = colors.HexColor("#1C1C1E")
TEXT_MUTED = colors.HexColor("#555860")
ACCENT = colors.HexColor("#1B4F72")
ACCENT_SOFT = colors.HexColor("#EBF2F7")
BORDER = colors.HexColor("#D5D8DC")
SURFACE = colors.HexColor("#F2F4F7")
GREEN = colors.HexColor("#1E8449")
AMBER = colors.HexColor("#B9770E")
RED = colors.HexColor("#B03A2E")


def draw_background(c: canvas.Canvas, slide_num: int, is_cover: bool = False) -> None:
    """Desenha fundo limpo, barra sutil superior e rodapé padronizado."""
    c.setFillColor(BG_COLOR)
    c.rect(0, 0, W, H, fill=1, stroke=0)

    # Faixa fina de acento no topo
    c.setFillColor(ACCENT)
    c.rect(0, H - 5, W, 5, fill=1, stroke=0)

    if not is_cover:
        # Rodapé discreto
        c.setStrokeColor(BORDER)
        c.setLineWidth(0.7)
        c.line(MARGIN_X, 38, W - MARGIN_X, 38)

        c.setFillColor(TEXT_MUTED)
        c.setFont("Helvetica", 9)
        c.drawString(MARGIN_X, 20, "Ergo-Friend  |  Projeto A3 — Computação Gráfica e Estruturas Matemáticas (UNIFACS)")
        c.drawRightString(W - MARGIN_X, 20, f"{slide_num} / {TOTAL_SLIDES}")


def draw_header(c: canvas.Canvas, kicker: str, title: str) -> float:
    """Desenha cabeçalho padrão do slide e retorna a coordenada Y útil abaixo dele."""
    c.setFillColor(ACCENT)
    c.setFont("Helvetica-Bold", 10)
    c.drawString(MARGIN_X, H - 46, kicker.upper())

    c.setFillColor(TEXT_MAIN)
    c.setFont("Helvetica-Bold", 24)
    c.drawString(MARGIN_X, H - 76, title)

    c.setStrokeColor(BORDER)
    c.setLineWidth(1.0)
    c.line(MARGIN_X, H - 90, W - MARGIN_X, H - 90)
    return H - 118


def draw_wrapped_text(
    c: canvas.Canvas,
    text: str,
    x: float,
    y: float,
    max_width: float,
    font: str = "Helvetica",
    size: float = 13,
    leading: float = 19,
    color=TEXT_MAIN,
) -> float:
    """Quebra texto em múltiplas linhas respeitando max_width e retorna Y final."""
    c.setFont(font, size)
    c.setFillColor(color)
    words = text.split()
    lines = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if c.stringWidth(candidate, font, size) <= max_width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)

    for line in lines:
        c.drawString(x, y, line)
        y -= leading
    return y


def draw_bullet(
    c: canvas.Canvas,
    lead: str,
    body: str,
    x: float,
    y: float,
    max_width: float,
    size: float = 13,
    leading: float = 19,
) -> float:
    """Desenha item de lista com destaque inicial em negrito."""
    c.setFillColor(ACCENT)
    c.circle(x + 4, y + 4, 2.5, fill=1, stroke=0)

    text_x = x + 16
    avail = max_width - 16

    if lead:
        c.setFont("Helvetica-Bold", size)
        c.setFillColor(TEXT_MAIN)
        lead_str = f"{lead} "
        lead_w = c.stringWidth(lead_str, "Helvetica-Bold", size)
        c.drawString(text_x, y, lead_str)

        # Primeira linha continua após o lead em negrito
        words = body.split()
        first_line = ""
        idx = 0
        c.setFont("Helvetica", size)
        for i, word in enumerate(words):
            cand = f"{first_line} {word}".strip()
            if lead_w + c.stringWidth(cand, "Helvetica", size) <= avail:
                first_line = cand
                idx = i + 1
            else:
                break
        c.drawString(text_x + lead_w, y, first_line)
        y -= leading
        rest = " ".join(words[idx:])
        if rest:
            y = draw_wrapped_text(c, rest, text_x, y, avail, "Helvetica", size, leading, TEXT_MAIN)
        return y - 6
    else:
        y = draw_wrapped_text(c, body, text_x, y, avail, "Helvetica", size, leading, TEXT_MAIN)
        return y - 6


def draw_arrow(c: canvas.Canvas, x1: float, y1: float, x2: float, y2: float, color=TEXT_MUTED) -> None:
    """Desenha seta vetorial limpa."""
    c.setStrokeColor(color)
    c.setFillColor(color)
    c.setLineWidth(1.4)
    c.line(x1, y1, x2, y2)
    angle = math.atan2(y2 - y1, x2 - x1)
    size = 6.5
    p = c.beginPath()
    p.moveTo(x2, y2)
    p.lineTo(x2 - size * math.cos(angle - 0.45), y2 - size * math.sin(angle - 0.45))
    p.lineTo(x2 - size * math.cos(angle + 0.45), y2 - size * math.sin(angle + 0.45))
    p.close()
    c.drawPath(p, fill=1, stroke=0)


# =====================================================================
# SLIDES
# =====================================================================

def slide_01_cover(c: canvas.Canvas) -> None:
    draw_background(c, 1, is_cover=True)

    # Barra vertical lateral discreta
    c.setFillColor(ACCENT)
    c.rect(MARGIN_X, 130, 4, 290, fill=1, stroke=0)

    x = MARGIN_X + 26
    c.setFillColor(ACCENT)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(x, 405, "UNIFACS  |  CIÊNCIA DA COMPUTAÇÃO  |  PROJETO A3 (2026.2)")

    c.setFillColor(TEXT_MAIN)
    c.setFont("Helvetica-Bold", 42)
    c.drawString(x, 348, "Ergo-Friend")

    c.setFillColor(TEXT_MUTED)
    c.setFont("Helvetica", 18)
    c.drawString(x, 314, "Monitor de Ergonomia e Postura em Tempo Real via Webcam")

    c.setFillColor(TEXT_MUTED)
    c.setFont("Helvetica", 12.5)
    c.drawString(x, 282, "Processamento de Imagens, Visão Computacional e Estruturas Matemáticas")

    # Metadados da equipe
    c.setStrokeColor(BORDER)
    c.setLineWidth(0.8)
    c.line(x, 250, W - MARGIN_X, 250)

    c.setFillColor(TEXT_MAIN)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(x, 224, "ALUNOS")
    c.setFont("Helvetica", 13)
    c.drawString(x, 204, "Bruno Melo   •   Fernando Mota   •   Lucas Lopes Albino")

    c.setFont("Helvetica-Bold", 11)
    c.drawString(x, 168, "PROFESSORES ORIENTADORES")
    c.setFont("Helvetica", 13)
    c.drawString(x, 148, "Alberlan Lopes   •   Inácio Borges   •   Norberto Maciel")

    c.setFillColor(TEXT_MUTED)
    c.setFont("Helvetica", 10)
    c.drawRightString(W - MARGIN_X, 24, "Entregável 4 — Apresentação Oral e Demonstração ao Vivo")


def slide_02_problem(c: canvas.Canvas) -> None:
    draw_background(c, 2)
    y = draw_header(c, "01 • Contexto e Objetivo", "O Problema Ergonômico e a Solução Proposta")

    # Coluna esquerda: Problema
    col_w = 400
    c.setFillColor(ACCENT)
    c.setFont("Helvetica-Bold", 14)
    c.drawString(MARGIN_X, y, "Situação-Problema")
    y_left = y - 28
    y_left = draw_bullet(
        c, "Desvios silenciosos:",
        "Longas jornadas no computador causam anteriorização do pescoço, assimetria de ombros e aproximação excessiva da tela.",
        MARGIN_X, y_left, col_w,
    )
    y_left = draw_bullet(
        c, "Falta de feedback contínuo:",
        "O usuário raramente percebe a perda de postura antes do surgimento de fadiga ou desconforto cervical.",
        MARGIN_X, y_left, col_w,
    )
    draw_bullet(
        c, "Desafio técnico:",
        "Monitorar a postura sem hardware dedicado, sem enviar imagens para a nuvem e sem falsos alarmes em movimentos rápidos.",
        MARGIN_X, y_left, col_w,
    )

    # Divisor vertical
    mid_x = W / 2
    c.setStrokeColor(BORDER)
    c.setLineWidth(0.8)
    c.line(mid_x, 76, mid_x, y + 10)

    # Coluna direita: Solução Ergo-Friend
    rx = mid_x + 28
    c.setFillColor(ACCENT)
    c.setFont("Helvetica-Bold", 14)
    c.drawString(rx, y, "A Solução: Ergo-Friend")
    y_right = y - 28
    y_right = draw_bullet(
        c, "Visão computacional local:",
        "Usa apenas a webcam comum a ~30 FPS, com processamento 100% offline na CPU.",
        rx, y_right, col_w,
    )
    y_right = draw_bullet(
        c, "Base matemática formal:",
        "Álgebra linear para ângulos posturais e filtro de recorrência linear (EMA) para eliminar ruído entre frames.",
        rx, y_right, col_w,
    )
    y_right = draw_bullet(
        c, "Calibração + tolerância de 30s:",
        "Registra a postura neutra individual (tecla C) e só dispara alerta sonoro quando o desvio persiste.",
        rx, y_right, col_w,
    )
    draw_bullet(
        c, "Entrega pronta para uso:",
        "Instalador Windows offline (ErgoFriend-Setup.exe) com interface desktop intuitiva.",
        rx, y_right, col_w,
    )


def slide_03_architecture(c: canvas.Canvas) -> None:
    draw_background(c, 3)
    y = draw_header(c, "02 • Arquitetura do Sistema", "Pipeline Modular em 5 Camadas")

    # Diagrama horizontal de 5 blocos
    stages = [
        ("1. Captura", "OpenCV", "Webcam 30 FPS\nEspelhamento\nBGR → RGB"),
        ("2. Pose", "MediaPipe", "PoseLandmarker\n33 landmarks\nModelo .task"),
        ("3. Matemática", "core/math_model", "Vetores & atan2\nMatrizes 3×3\nFiltro EMA"),
        ("4. Análise", "posture_analyzer", "Baseline (C)\nRegras ergon.\nHisterese 30s"),
        ("5. Interface", "CustomTkinter", "Overlay + Cards\nBarra de timer\nÁudio async"),
    ]

    box_w = 148
    box_h = 136
    gap = 27
    start_x = MARGIN_X
    box_y = y - 148

    for idx, (title, sub, desc) in enumerate(stages):
        bx = start_x + idx * (box_w + gap)
        c.setFillColor(SURFACE)
        c.setStrokeColor(ACCENT if idx in (2, 3) else BORDER)
        c.setLineWidth(1.5 if idx in (2, 3) else 1.0)
        c.roundRect(bx, box_y, box_w, box_h, 5, fill=1, stroke=1)

        # Topo colorido sutil
        c.setFillColor(ACCENT if idx in (2, 3) else TEXT_MAIN)
        c.setFont("Helvetica-Bold", 12.5)
        c.drawCentredString(bx + box_w / 2, box_y + box_h - 24, title)

        c.setFillColor(ACCENT)
        c.setFont("Helvetica-Bold", 10)
        c.drawCentredString(bx + box_w / 2, box_y + box_h - 42, sub)

        c.setStrokeColor(BORDER)
        c.setLineWidth(0.6)
        c.line(bx + 14, box_y + box_h - 52, bx + box_w - 14, box_y + box_h - 52)

        c.setFillColor(TEXT_MUTED)
        c.setFont("Helvetica", 10)
        dy = box_y + box_h - 70
        for line in desc.split("\n"):
            c.drawCentredString(bx + box_w / 2, dy, line)
            dy -= 16

        if idx < len(stages) - 1:
            draw_arrow(c, bx + box_w + 3, box_y + box_h / 2, bx + box_w + gap - 3, box_y + box_h / 2)

    # Decisões arquiteturais abaixo
    notes_y = box_y - 36
    c.setFillColor(ACCENT)
    c.setFont("Helvetica-Bold", 13)
    c.drawString(MARGIN_X, notes_y, "Decisões de Engenharia")

    ny = notes_y - 24
    ny = draw_bullet(
        c, "Desacoplamento total:",
        "O núcleo matemático (core/) e o analisador (analysis/) não dependem da GUI nem da webcam, permitindo testes determinísticos.",
        MARGIN_X, ny, W - 2 * MARGIN_X, size=12.5, leading=18,
    )
    ny = draw_bullet(
        c, "Alertas não-bloqueantes:",
        "O gerenciador sonoro (alerts/audio_alert.py) executa em daemon threads com debounce de 4s, mantendo o vídeo fluido.",
        MARGIN_X, ny, W - 2 * MARGIN_X, size=12.5, leading=18,
    )
    draw_bullet(
        c, "Execução 100% offline:",
        "Pesos do modelo pose_landmarker_lite.task (5,5 MB) embutidos no executável via sys._MEIPASS.",
        MARGIN_X, ny, W - 2 * MARGIN_X, size=12.5, leading=18,
    )


def slide_04_vision(c: canvas.Canvas) -> None:
    draw_background(c, 4)
    y = draw_header(c, "03 • Processamento de Imagens e Visão Computacional", "Extração de Landmarks e Sobreposição Esquelética")

    # Esquerda: explicação técnica
    left_w = 470
    yl = y
    yl = draw_bullet(
        c, "Pré-processamento de frame:",
        "Captura via OpenCV (cv2.VideoCapture), espelhamento horizontal (cv2.flip) para feedback tipo espelho e conversão BGR → RGB.",
        MARGIN_X, yl, left_w,
    )
    yl = draw_bullet(
        c, "Inferência BlazePose (MediaPipe Tasks):",
        "API moderna PoseLandmarker extrai 33 marcos corporais normalizados em [0, 1] com limiar de confiança 0,5.",
        MARGIN_X, yl, left_w,
    )
    yl = draw_bullet(
        c, "Subconjunto ergonômico prioritário:",
        "Nariz (p0), orelhas (p7, p8) e ombros (p11, p12) — estáveis mesmo quando o usuário está sentado em mesa de trabalho.",
        MARGIN_X, yl, left_w,
    )
    draw_bullet(
        c, "Renderização vetorial (HUD):",
        "Linhas e nós articulares desenhados com antialiasing (cv2.LINE_AA), alternando cor conforme o estado (Verde / Âmbar / Vermelho).",
        MARGIN_X, yl, left_w,
    )

    # Direita: diagrama vetorial anatômico
    dx, dy, dw, dh = 560, 86, 344, 326
    c.setFillColor(SURFACE)
    c.setStrokeColor(BORDER)
    c.setLineWidth(1.0)
    c.roundRect(dx, dy, dw, dh, 6, fill=1, stroke=1)

    c.setFillColor(TEXT_MUTED)
    c.setFont("Helvetica-Bold", 10)
    c.drawCentredString(dx + dw / 2, dy + dh - 20, "GEOMETRIA DOS LANDMARKS NA IMAGEM")

    # Coordenadas do esqueleto ilustrativo
    cx = dx + dw / 2
    p0 = (cx + 16, dy + 216)       # nariz (levemente inclinado para ilustrar theta)
    p7 = (cx + 66, dy + 244)       # orelha esquerda anatômica (direita da imagem)
    p8 = (cx - 30, dy + 248)       # orelha direita anatômica (esquerda da imagem)
    p11 = (cx + 96, dy + 118)      # ombro esquerdo anatômico
    p12 = (cx - 96, dy + 126)      # ombro direito anatômico
    ms = (cx, (p11[1] + p12[1]) / 2)

    # Eixo vertical de referência u_v (tracejado)
    c.setStrokeColor(TEXT_MUTED)
    c.setDash(4, 3)
    c.setLineWidth(1.0)
    c.line(ms[0], ms[1], ms[0], dy + 278)
    c.setDash()

    c.setFillColor(TEXT_MUTED)
    c.setFont("Helvetica-Oblique", 10)
    c.drawString(ms[0] - 58, dy + 272, "u_v = [0, -1]")

    # Segmentos do esqueleto
    c.setStrokeColor(ACCENT)
    c.setLineWidth(2.2)
    c.line(p12[0], p12[1], p11[0], p11[1])  # linha dos ombros v_s
    c.line(ms[0], ms[1], p0[0], p0[1])      # vetor do pescoço v_n
    c.line(p8[0], p8[1], p7[0], p7[1])      # linha das orelhas v_e
    c.line(p8[0], p8[1], p0[0], p0[1])
    c.line(p7[0], p7[1], p0[0], p0[1])

    # Nós articulares
    pts = [
        (p0, "p0 (Nariz)", 10, -12),
        (p7, "p7 (Orelha E)", 10, -3),
        (p8, "p8 (Orelha D)", -80, -3),
        (p11, "p11 (Ombro E)", -24, -20),
        (p12, "p12 (Ombro D)", -34, -20),
        (ms, "m_s", 8, -16),
    ]
    for (px, py), label, ox, oy in pts:
        c.setFillColor(BG_COLOR)
        c.setStrokeColor(ACCENT)
        c.setLineWidth(1.8)
        c.circle(px, py, 5, fill=1, stroke=1)
        c.setFillColor(TEXT_MAIN)
        c.setFont("Helvetica-Bold", 9.5)
        c.drawString(px + ox, py + oy, label)

    # Anotação dos vetores
    c.setFillColor(ACCENT)
    c.setFont("Helvetica-Bold", 10.5)
    c.drawString(cx + 14, dy + 178, "v_n")
    c.drawString(cx + 36, dy + 105, "v_s")

    # Legenda inferior do box
    c.setFillColor(TEXT_MUTED)
    c.setFont("Helvetica", 9.5)
    c.drawCentredString(dx + dw / 2, dy + 18, "Sistema de imagem OpenCV: origem no topo-esquerda (y cresce p/ baixo)")


def slide_05_math_linear(c: canvas.Canvas) -> None:
    draw_background(c, 5)
    y = draw_header(c, "04 • Fundamentação Matemática", "Álgebra Linear, Trigonometria e Matrizes Homogêneas")

    # Bloco 1: Equações centrais (esquerda)
    lx = MARGIN_X
    c.setFillColor(ACCENT)
    c.setFont("Helvetica-Bold", 13.5)
    c.drawString(lx, y, "1. Modelagem Vetorial da Postura")

    formulas = [
        ("Ponto médio dos ombros:", "m_s = (p11 + p12) / 2"),
        ("Vetor orientado do pescoço:", "v_n = p0 - m_s"),
        ("Ângulo cervical (produto escalar):", "theta = arccos( clip( (v_n · u_v) / ||v_n|| , -1, 1 ) )"),
        ("Distância inter-ombros (proximidade):", "d_s = ||p12 - p11|| = sqrt((x12 - x11)² + (y12 - y11)²)"),
    ]
    fy = y - 28
    for label, eq in formulas:
        c.setFillColor(TEXT_MUTED)
        c.setFont("Helvetica-Bold", 10.5)
        c.drawString(lx, fy, label)
        fy -= 17
        c.setFillColor(SURFACE)
        c.setStrokeColor(BORDER)
        c.setLineWidth(0.7)
        c.roundRect(lx, fy - 7, 430, 22, 3, fill=1, stroke=1)
        c.setFillColor(TEXT_MAIN)
        c.setFont("Courier-Bold", 10.5)
        c.drawString(lx + 10, fy, eq)
        fy -= 28

    # Bloco 2: Canonização frontal + Matrizes homogêneas (direita)
    rx = 524
    rw = W - MARGIN_X - rx
    c.setFillColor(ACCENT)
    c.setFont("Helvetica-Bold", 13.5)
    c.drawString(rx, y, "2. Correção Frontal do atan2")

    ry = y - 24
    ry = draw_wrapped_text(
        c,
        "Em câmera frontal, p12.x < p11.x gera v_s.x < 0, fazendo atan2(v_s.y, v_s.x) retornar valores próximos de ±180° (ex.: 177,6° para 2,4° reais).",
        rx, ry, rw, size=11.5, leading=16.5, color=TEXT_MAIN,
    )
    ry -= 6
    c.setFillColor(ACCENT_SOFT)
    c.setStrokeColor(ACCENT)
    c.setLineWidth(0.8)
    c.roundRect(rx, ry - 26, rw, 34, 4, fill=1, stroke=1)
    c.setFillColor(ACCENT)
    c.setFont("Courier-Bold", 10.5)
    c.drawString(rx + 10, ry - 6, "Se v.x < 0: v <- -v   =>   phi in [-90°, +90°]")
    c.setFont("Helvetica", 9.5)
    c.setFillColor(TEXT_MUTED)
    c.drawString(rx + 10, ry - 20, "Elimina salto descontínuo em ±180° nos ombros e orelhas.")

    # Matrizes Homogêneas 3x3
    my = ry - 56
    c.setFillColor(ACCENT)
    c.setFont("Helvetica-Bold", 13.5)
    c.drawString(rx, my, "3. Matrizes Homogêneas 3×3 — Grupo SE(2)")
    my -= 22
    c.setFillColor(SURFACE)
    c.setStrokeColor(BORDER)
    c.roundRect(rx, my - 64, rw, 72, 4, fill=1, stroke=1)

    c.setFillColor(TEXT_MAIN)
    c.setFont("Courier", 10)
    c.drawString(rx + 12, my - 10, "R(a) = [ cos a  -sin a  0 ]   T(tx,ty) = [ 1  0  tx ]")
    c.drawString(rx + 12, my - 25, "       [ sin a   cos a  0 ]              [ 0  1  ty ]")
    c.drawString(rx + 12, my - 40, "       [   0       0    1 ]              [ 0  0   1 ]")
    c.setFillColor(TEXT_MUTED)
    c.setFont("Helvetica", 9.5)
    c.drawString(rx + 12, my - 56, "Validado em testes: det(R)=1, R·R^T=I e R(a)·R(-a)=I.")


def slide_06_recurrence(c: canvas.Canvas) -> None:
    draw_background(c, 6)
    y = draw_header(c, "05 • Estruturas Matemáticas", "Relação de Recorrência Linear (EMA) e Histerese Temporal")

    # Esquerda: Equação EMA + Gráfico vetorial
    lx = MARGIN_X
    c.setFillColor(ACCENT)
    c.setFont("Helvetica-Bold", 13)
    c.drawString(lx, y, "Filtro de Suavização Temporal (EMA — 1ª Ordem)")

    c.setFillColor(SURFACE)
    c.setStrokeColor(BORDER)
    c.roundRect(lx, y - 42, 430, 30, 4, fill=1, stroke=1)
    c.setFillColor(TEXT_MAIN)
    c.setFont("Courier-Bold", 10.5)
    c.drawCentredString(lx + 215, y - 31, "theta_n = alpha * theta_n^(med) + (1 - alpha) * theta_(n-1)")

    # Gráfico vetorial: Sinal Bruto (jitter) vs EMA (alpha = 0.25)
    gx, gy, gw, gh = lx, 96, 430, 232
    c.setFillColor(colors.white)
    c.setStrokeColor(BORDER)
    c.setLineWidth(0.9)
    c.rect(gx, gy, gw, gh, fill=1, stroke=1)

    # Eixos internos
    pad_l, pad_r, pad_b, pad_t = 38, 16, 28, 28
    plot_x0, plot_y0 = gx + pad_l, gy + pad_b
    plot_w, plot_h = gw - pad_l - pad_r, gh - pad_b - pad_t

    c.setStrokeColor(BORDER)
    c.setLineWidth(0.6)
    for deg in (0, 10, 20, 30):
        yy = plot_y0 + (deg / 30.0) * plot_h
        c.line(plot_x0, yy, plot_x0 + plot_w, yy)
        c.setFillColor(TEXT_MUTED)
        c.setFont("Helvetica", 8.5)
        c.drawRightString(plot_x0 - 6, yy - 3, f"{deg}°")

    # Limiar ergonômico 15° (tracejado)
    y15 = plot_y0 + (15.0 / 30.0) * plot_h
    c.setStrokeColor(AMBER)
    c.setDash(4, 3)
    c.line(plot_x0, y15, plot_x0 + plot_w, y15)
    c.setDash()
    c.setFillColor(AMBER)
    c.setFont("Helvetica-Bold", 8.5)
    c.drawRightString(plot_x0 + plot_w - 4, y15 + 4, "Limiar 15°")

    # Dados simulados (salto de postura + jitter)
    raw = [4, 7, 2, 6, 3, 5, 22, 18, 25, 19, 24, 20, 23, 19, 22, 21, 5, 8, 3, 6, 4, 5]
    alpha = 0.25
    ema = []
    cur = raw[0]
    for v in raw:
        cur = alpha * v + (1 - alpha) * cur
        ema.append(cur)

    def to_pt(i: int, val: float):
        px = plot_x0 + (i / (len(raw) - 1)) * plot_w
        py = plot_y0 + (val / 30.0) * plot_h
        return px, py

    # Curva bruta (cinza claro)
    c.setStrokeColor(colors.HexColor("#AEB6BF"))
    c.setLineWidth(1.3)
    for i in range(len(raw) - 1):
        x1, y1 = to_pt(i, raw[i])
        x2, y2 = to_pt(i + 1, raw[i + 1])
        c.line(x1, y1, x2, y2)

    # Curva suavizada EMA (azul forte)
    c.setStrokeColor(ACCENT)
    c.setLineWidth(2.4)
    for i in range(len(ema) - 1):
        x1, y1 = to_pt(i, ema[i])
        x2, y2 = to_pt(i + 1, ema[i + 1])
        c.line(x1, y1, x2, y2)

    # Legenda do gráfico
    c.setFillColor(colors.HexColor("#AEB6BF"))
    c.rect(plot_x0 + 6, gy + gh - 18, 12, 3, fill=1, stroke=0)
    c.setFillColor(TEXT_MUTED)
    c.setFont("Helvetica", 9)
    c.drawString(plot_x0 + 22, gy + gh - 20, "Leitura bruta (jitter)")

    c.setFillColor(ACCENT)
    c.rect(plot_x0 + 132, gy + gh - 18, 12, 3, fill=1, stroke=0)
    c.setFillColor(TEXT_MAIN)
    c.drawString(plot_x0 + 148, gy + gh - 20, "EMA suavizado (alpha = 0,25)")

    c.setFillColor(TEXT_MUTED)
    c.setFont("Helvetica", 8.5)
    c.drawCentredString(plot_x0 + plot_w / 2, gy + 8, "Frames (n)")

    # Direita: Máquina de estados e histerese
    rx = 524
    rw = W - MARGIN_X - rx
    c.setFillColor(ACCENT)
    c.setFont("Helvetica-Bold", 13)
    c.drawString(rx, y, "Máquina de Estados e Histerese (30s)")

    states = [
        ("GOOD", GREEN, "Desvios dentro dos limites → timer decai suavemente (-1,5·dt)."),
        ("WARNING", AMBER, "Violação ativa abaixo de 30s → barra de progresso acumula (+dt)."),
        ("BAD", RED, "Má postura contínua >= 30s → alerta sonoro não-bloqueante."),
        ("CALIBRATING", ACCENT, "Captura 30 amostras da postura ereta para definir o baseline."),
    ]
    sy = y - 28
    for name, col, desc in states:
        c.setFillColor(SURFACE)
        c.setStrokeColor(BORDER)
        c.roundRect(rx, sy - 44, rw, 50, 4, fill=1, stroke=1)
        c.setFillColor(col)
        c.rect(rx, sy - 44, 5, 50, fill=1, stroke=0)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(rx + 14, sy - 10, name)
        draw_wrapped_text(c, desc, rx + 14, sy - 26, rw - 24, size=10, leading=13.5, color=TEXT_MUTED)
        sy -= 62

    draw_wrapped_text(
        c,
        "Proteção numérica: medições corrompidas (NaN/Inf) são descartadas sem envenenar o estado acumulado da recorrência.",
        rx, sy - 6, rw, size=10.5, leading=15, color=TEXT_MUTED,
    )


def slide_07_development(c: canvas.Canvas) -> None:
    draw_background(c, 7)
    y = draw_header(c, "06 • Processo de Desenvolvimento", "Engenharia Incremental, Validação Real e CI/CD")

    # Coluna esquerda: fluxo incremental & bug real corrigido
    col_w = 406
    c.setFillColor(ACCENT)
    c.setFont("Helvetica-Bold", 13.5)
    c.drawString(MARGIN_X, y, "Evolução Incremental em Branches")

    yl = y - 26
    yl = draw_bullet(
        c, "Etapa 1 — Núcleo Matemático:",
        "Modelagem formal, matrizes 3×3, filtro EMA e 17 testes unitários incluindo edge cases.",
        MARGIN_X, yl, col_w, size=12, leading=17.5,
    )
    yl = draw_bullet(
        c, "Etapa 2 — Visão & Análise:",
        "Integração MediaPipe Tasks, calibração por baseline, histerese de 30s e testes de máquina de estados.",
        MARGIN_X, yl, col_w, size=12, leading=17.5,
    )
    yl = draw_bullet(
        c, "Etapa 3 — Interface & Alertas:",
        "GUI desktop em CustomTkinter com cartões de métricas, sliders em tempo real e alertas assíncronos.",
        MARGIN_X, yl, col_w, size=12, leading=17.5,
    )
    draw_bullet(
        c, "Etapa 4 — Empacotamento & Web:",
        "Instalador Windows (PyInstaller + Inno Setup), GitHub Actions e página pública em GitHub Pages.",
        MARGIN_X, yl, col_w, size=12, leading=17.5,
    )

    # Coluna direita: destaque do bug real + automação
    rx = 500
    rw = W - MARGIN_X - rx

    c.setFillColor(ACCENT_SOFT)
    c.setStrokeColor(ACCENT)
    c.setLineWidth(1.0)
    c.roundRect(rx, y - 146, rw, 152, 5, fill=1, stroke=1)

    c.setFillColor(ACCENT)
    c.setFont("Helvetica-Bold", 12.5)
    c.drawString(rx + 16, y - 16, "Caso Real de Depuração (fix/shoulder-posture)")
    draw_wrapped_text(
        c,
        "Durante o teste em laptop, o card de ombros exibia 177,6° para ombros praticamente nivelados (2,4°). A causa raiz era v_s.x < 0 em câmera frontal levando atan2 ao 2º/3º quadrante (±180°). A canonização para v_x >= 0 eliminou o erro e adicionamos testes de regressão frontal.",
        rx + 16, y - 40, rw - 32, size=11, leading=16, color=TEXT_MAIN,
    )

    # Caixa de CI/CD
    cy = y - 178
    c.setFillColor(ACCENT)
    c.setFont("Helvetica-Bold", 13.5)
    c.drawString(rx, cy, "Automação (GitHub Actions)")
    cy -= 24
    cy = draw_bullet(
        c, "ci.yml:",
        "Executa pytest com relatório de cobertura em todo push e Pull Request.",
        rx, cy, rw, size=12, leading=17,
    )
    draw_bullet(
        c, "release.yml:",
        "Em toda tag v*, valida testes, gera o executável, compila ErgoFriend-Setup.exe e publica a GitHub Release.",
        rx, cy, rw, size=12, leading=17,
    )


def slide_08_results(c: canvas.Canvas) -> None:
    draw_background(c, 8)
    y = draw_header(c, "07 • Resultados Obtidos", "Métricas de Qualidade, Desempenho e Entregáveis")

    # 4 KPIs no topo (estilo limpo, sem exageros)
    kpis = [
        ("26 / 26", "Testes Unitários", "100% passando (pytest)"),
        ("99%", "Cobertura Total", "100% math • 97% analysis"),
        ("~30 FPS", "Tempo Real (CPU)", "Sem GPU • 100% offline"),
        ("v1.0.3", "Instalador Windows", "Setup.exe via CI/CD"),
    ]
    kw = 196
    kgap = 21
    ky = y - 92
    for i, (val, label, sub) in enumerate(kpis):
        kx = MARGIN_X + i * (kw + kgap)
        c.setFillColor(SURFACE)
        c.setStrokeColor(BORDER)
        c.setLineWidth(1.0)
        c.roundRect(kx, ky, kw, 90, 5, fill=1, stroke=1)
        c.setFillColor(ACCENT)
        c.setFont("Helvetica-Bold", 26)
        c.drawCentredString(kx + kw / 2, ky + 50, val)
        c.setFillColor(TEXT_MAIN)
        c.setFont("Helvetica-Bold", 11)
        c.drawCentredString(kx + kw / 2, ky + 30, label)
        c.setFillColor(TEXT_MUTED)
        c.setFont("Helvetica", 9.5)
        c.drawCentredString(kx + kw / 2, ky + 14, sub)

    # Tabela de entregas validadas
    ty = ky - 34
    c.setFillColor(ACCENT)
    c.setFont("Helvetica-Bold", 13)
    c.drawString(MARGIN_X, ty, "Resumo dos Entregáveis do Projeto A3")

    rows = [
        ("Entregável 1", "Relatório Teórico", "Fundamentação em processamento de imagens e ergonomia (RelatorioA3.pdf)"),
        ("Entregável 2", "Protótipo Funcional", "Aplicação Python + MediaPipe + CustomTkinter + Instalador ErgoFriend-Setup.exe"),
        ("Entregável 3", "Documentação Técnica", "ARQUITETURA.md, RelatorioTecnico_Entrega2.pdf (LaTeX), README e GitHub Pages"),
        ("Entregável 4", "Apresentação Oral", "Slides objetivos (este material) + demonstração ao vivo do aplicativo"),
    ]

    row_y = ty - 28
    col1, col2, col3 = MARGIN_X, MARGIN_X + 115, MARGIN_X + 275
    for idx, (e_num, e_name, e_desc) in enumerate(rows):
        if idx % 2 == 0:
            c.setFillColor(SURFACE)
            c.rect(MARGIN_X, row_y - 8, W - 2 * MARGIN_X, 28, fill=1, stroke=0)
        c.setFillColor(ACCENT)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(col1 + 8, row_y + 2, e_num)
        c.setFillColor(TEXT_MAIN)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(col2, row_y + 2, e_name)
        c.setFillColor(TEXT_MUTED)
        c.setFont("Helvetica", 10.5)
        c.drawString(col3, row_y + 2, e_desc)
        row_y -= 32


def slide_09_demo(c: canvas.Canvas, video_url: Optional[str] = None) -> None:
    draw_background(c, 9)
    y = draw_header(c, "08 • Interação ao Vivo", "Roteiro da Demonstração do Protótipo")

    steps = [
        ("01", "Inicialização e Captura", "Abrir o ErgoFriend instalado no Windows e pressionar Espaço (ou clicar em Iniciar Monitoramento) para ativar a webcam e o esqueleto."),
        ("02", "Calibração Neutra (Tecla C)", "Manter postura ereta por ~1 segundo (30 amostras) para registrar os ângulos de referência individuais e a distância base."),
        ("03", "Simulação de Desvio Postural", "Inclinar o pescoço, desalinhar os ombros ou aproximar-se da tela: observar a transição Verde → Âmbar (WARNING) e o avanço da barra."),
        ("04", "Alerta Sonoro e Recuperação", "Manter o desvio até atingir a tolerância (BAD — vermelho + bipe assíncrono) e retornar à postura ereta mostrando o decaimento suave."),
    ]

    sy = y - 10
    for num, title, desc in steps:
        c.setFillColor(ACCENT)
        c.circle(MARGIN_X + 20, sy - 14, 18, fill=1, stroke=0)
        c.setFillColor(colors.white)
        c.setFont("Helvetica-Bold", 13)
        c.drawCentredString(MARGIN_X + 20, sy - 19, num)

        c.setFillColor(TEXT_MAIN)
        c.setFont("Helvetica-Bold", 14)
        c.drawString(MARGIN_X + 54, sy - 8, title)
        draw_wrapped_text(c, desc, MARGIN_X + 54, sy - 28, W - 2 * MARGIN_X - 54, size=12, leading=17, color=TEXT_MUTED)
        sy -= 86

    pages_url = "https://fmotaf.github.io/ergo-friend/"
    bar_y, bar_h = 54, 38
    total_w = W - 2 * MARGIN_X

    if video_url:
        # 2 blocos clicáveis lado a lado (somente em build local com --video-url / DEMO_VIDEO_URL)
        gap = 16
        left_w = (total_w - gap) * 0.56
        right_w = total_w - gap - left_w
        left_x = MARGIN_X
        right_x = left_x + left_w + gap

        c.setFillColor(SURFACE)
        c.setStrokeColor(BORDER)
        c.setLineWidth(1.0)
        c.roundRect(left_x, bar_y, left_w, bar_h, 4, fill=1, stroke=1)
        c.setFillColor(TEXT_MAIN)
        c.setFont("Helvetica-Bold", 10.5)
        c.drawCentredString(left_x + left_w / 2, bar_y + 21, "Página pública e instalador")
        c.setFillColor(ACCENT)
        c.setFont("Helvetica", 9.5)
        c.drawCentredString(left_x + left_w / 2, bar_y + 7, pages_url)
        c.linkURL(pages_url, (left_x, bar_y, left_x + left_w, bar_y + bar_h), relative=0)

        c.setFillColor(ACCENT)
        c.setStrokeColor(ACCENT)
        c.roundRect(right_x, bar_y, right_w, bar_h, 4, fill=1, stroke=1)
        c.setFillColor(colors.white)
        c.setFont("Helvetica-Bold", 11)
        c.drawCentredString(right_x + right_w / 2, bar_y + 20, "Assistir vídeo de demonstração")
        c.setFont("Helvetica", 9)
        c.drawCentredString(right_x + right_w / 2, bar_y + 7, "Clique aqui para abrir o vídeo no navegador")
        c.linkURL(video_url, (right_x, bar_y, right_x + right_w, bar_y + bar_h), relative=0)
    else:
        # Versão pública (GitHub): apenas o link clicável da GitHub Page
        c.setFillColor(ACCENT_SOFT)
        c.setStrokeColor(ACCENT)
        c.roundRect(MARGIN_X, 56, total_w, 34, 4, fill=1, stroke=1)
        c.setFillColor(ACCENT)
        c.setFont("Helvetica-Bold", 11.5)
        c.drawCentredString(
            W / 2, 69,
            f"Página pública e download do instalador:  {pages_url}",
        )
        c.linkURL(pages_url, (MARGIN_X, 56, MARGIN_X + total_w, 90), relative=0)


def slide_10_conclusion(c: canvas.Canvas) -> None:
    draw_background(c, 10)
    y = draw_header(c, "09 • Encerramento", "Conclusão, Trabalhos Futuros e Referências")

    col_w = 406
    c.setFillColor(ACCENT)
    c.setFont("Helvetica-Bold", 13.5)
    c.drawString(MARGIN_X, y, "Conclusão")
    yl = y - 24
    yl = draw_wrapped_text(
        c,
        "O Ergo-Friend demonstrou como técnicas de processamento de imagens, visão computacional, álgebra linear e recorrências matemáticas se combinam para resolver um problema cotidiano de ergonomia com privacidade, leveza e rigor de engenharia.",
        MARGIN_X, yl, col_w, size=12, leading=18, color=TEXT_MAIN,
    )

    yl -= 18
    c.setFillColor(ACCENT)
    c.setFont("Helvetica-Bold", 13.5)
    c.drawString(MARGIN_X, yl, "Trabalhos Futuros")
    yl -= 24
    yl = draw_bullet(c, "Multiplataforma:", "Empacotamento nativo para macOS (.dmg via GitHub Actions) e Linux.", MARGIN_X, yl, col_w, size=11.5, leading=16.5)
    yl = draw_bullet(c, "Histórico ergonômico:", "Gráficos diários de tempo em boa postura e pausas ativas.", MARGIN_X, yl, col_w, size=11.5, leading=16.5)
    draw_bullet(c, "Análise 3D avançada:", "Detecção de encurvamento frontal usando profundidade relativa z.", MARGIN_X, yl, col_w, size=11.5, leading=16.5)

    # Direita: Referências Bibliográficas (ABNT)
    rx = 500
    rw = W - MARGIN_X - rx
    c.setFillColor(ACCENT)
    c.setFont("Helvetica-Bold", 13.5)
    c.drawString(rx, y, "Referências Bibliográficas")

    refs = [
        "GONZALEZ, R. C.; WOODS, R. E. Processamento Digital de Imagens. 3. ed. São Paulo: Pearson Prentice Hall, 2010.",
        "FRIGERI, S. R.; JR, C. A. C.; ROMANINI, A. Computação Gráfica. Porto Alegre: SAGAH, 2018.",
        "BAZAREVSKY, V. et al. BlazePose: On-device Real-time Body Pose Tracking. Google Research, arXiv:2006.10204, 2020.",
        "BRADSKI, G. The OpenCV Library. Dr. Dobb's Journal of Software Tools, 2000.",
        "HARRIS, C. R. et al. Array programming with NumPy. Nature, v. 585, p. 357–362, 2020.",
    ]
    ry = y - 24
    for ref in refs:
        ry = draw_wrapped_text(c, ref, rx, ry, rw, size=10, leading=14.5, color=TEXT_MUTED)
        ry -= 8

    # Obrigado
    c.setFillColor(TEXT_MAIN)
    c.setFont("Helvetica-Bold", 15)
    c.drawString(rx, 74, "Obrigado!  Perguntas?")


def main() -> None:
    parser = argparse.ArgumentParser(description="Gera a apresentação PDF 16:9 do Ergo-Friend.")
    parser.add_argument(
        "--video-url",
        default=os.environ.get("DEMO_VIDEO_URL"),
        help="URL opcional de vídeo de demonstração (somente para cópia local; não commitar URLs privadas).",
    )
    parser.add_argument(
        "--output",
        default="Apresentacao_A3_ErgoFriend.pdf",
        help="Caminho do PDF de saída (padrão: Apresentacao_A3_ErgoFriend.pdf).",
    )
    args = parser.parse_args()

    output_path = args.output
    c = canvas.Canvas(output_path, pagesize=(W, H))
    c.setTitle("Ergo-Friend — Apresentação Projeto A3 (UNIFACS)")
    c.setAuthor("Bruno Melo, Fernando Mota, Lucas Lopes Albino")

    slides = [
        slide_01_cover,
        slide_02_problem,
        slide_03_architecture,
        slide_04_vision,
        slide_05_math_linear,
        slide_06_recurrence,
        slide_07_development,
        slide_08_results,
        lambda cv: slide_09_demo(cv, video_url=args.video_url),
        slide_10_conclusion,
    ]
    for idx, render_fn in enumerate(slides):
        render_fn(c)
        if idx < len(slides) - 1:
            c.showPage()

    c.save()
    mode = "com link de vídeo (local)" if args.video_url else "versão pública (sem URL privada)"
    print(f"[slides] Apresentação gerada com sucesso: {output_path} ({len(slides)} slides 16:9 — {mode})")


if __name__ == "__main__":
    main()
