import math
import sys
import pygame
import serial

# --- Configurações ---
PORTA_SERIAL = "COM3"
BAUD_RATE = 9600
LARGURA, ALTURA = 900, 560
DISTANCIA_MAX_CM = 60

# --- Cores ---
PRETO = (8, 14, 10)
VERDE_ESCURO = (20, 90, 40)
VERDE_CLARO = (40, 255, 110)
VERMELHO = (255, 60, 60)
BRANCO = (230, 240, 235)

# --- Conexão Serial (não bloqueante) ---

try:
    ser = serial.Serial(PORTA_SERIAL, BAUD_RATE, timeout=0)
except serial.SerialException as erro:
    print(f"Erro ao abrir a porta {PORTA_SERIAL}: {erro}")
    print("Verifique se o Monitor Serial da Arduino IDE está fechado.")
    sys.exit(1)

# --- Inicialização do Pygame ---
pygame.init()
tela = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("Sonar")
relogio = pygame.time.Clock()
fonte = pygame.font.SysFont("consolas", 20)
fonte_menor = pygame.font.SysFont("consolas", 15)

cx, cy = LARGURA // 2, ALTURA - 80
raio_radar = min(LARGURA // 2 - 50, ALTURA - 130)

buffer_serial = ""
angulo_atual = 90
tempo_resposta_us = 0
distancia_cm = 0.0
# Armazena pontos detectados: {angulo: (distancia_cm, vida_restante)}
deteccoes = {}

def ler_serial():
    global buffer_serial, angulo_atual, tempo_resposta_us, distancia_cm
    if ser.in_waiting > 0:
        buffer_serial += ser.read(ser.in_waiting).decode("ascii", errors="ignore")
        while "\n" in buffer_serial:
            linha, buffer_serial = buffer_serial.split("\n", 1)
            linha = linha.strip()
            if "," in linha:
                partes = linha.split(",")
                if len(partes) == 2:
                    try:
                        ang = int(partes[0])
                        dur = int(partes[1])
                        angulo_atual = max(0, min(180, ang))
                        tempo_resposta_us = max(0, dur)
                        distancia_cm = (tempo_resposta_us * 0.034) / 2.0
                        
                        if 0 < tempo_resposta_us and distancia_cm <= DISTANCIA_MAX_CM:
                            deteccoes[angulo_atual] = [distancia_cm, 120]
                        elif angulo_atual in deteccoes:
                            del deteccoes[angulo_atual]
                    except ValueError:
                        pass

def polar_para_tela(ang_graus, dist_cm):
    rad = math.radians(ang_graus)
    escala = min(dist_cm, DISTANCIA_MAX_CM) / DISTANCIA_MAX_CM
    r = escala * raio_radar
    x = cx + r * math.cos(rad)
    y = cy - r * math.sin(rad)
    return int(x), int(y)

rodando = True
while rodando:
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            rodando = False
    
    ler_serial()
    
    tela.fill(PRETO)
    
    # Desenhar arcos de distância (4 anéis)
    for i in range(1, 5):
        r = int(raio_radar * (i / 4))
        rect = pygame.Rect(cx - r, cy - r, r * 2, r * 2)
        pygame.draw.arc(tela, VERDE_ESCURO, rect, 0, math.pi, 2)
        dist_anel = int(DISTANCIA_MAX_CM * (i / 4))
        label = fonte_menor.render(f"{dist_anel}cm", True, VERDE_ESCURO)
        tela.blit(label, (cx + r - 28, cy + 8))
    
    # Desenhar linhas angulares de referência
    for ang in (0, 30, 60, 90, 120, 150, 180):
        px, py = polar_para_tela(ang, DISTANCIA_MAX_CM)
        pygame.draw.line(tela, VERDE_ESCURO, (cx, cy), (px, py), 1)
        lx, ly = polar_para_tela(ang, DISTANCIA_MAX_CM * 1.07)
        txt = fonte_menor.render(f"{ang}°", True, VERDE_ESCURO)
        tela.blit(txt, (lx - txt.get_width() // 2, ly - txt.get_height() // 2))
        
    # Desenhar pontos detectados com desvanecimento gradual
    remover = []
    for ang, dados in deteccoes.items():
        dist, vida = dados
        px, py = polar_para_tela(ang, dist)
        intensidade = max(60, min(255, int(255 * (vida / 120))))
        pygame.draw.circle(tela, (intensidade, 30, 30), (px, py), 6)
        dados[1] -= 1
        if dados[1] <= 0:
            remover.append(ang)
    for ang in remover:
        del deteccoes[ang]
    
    # Desenhar linha de varredura do ângulo atual
    vx, vy = polar_para_tela(angulo_atual, DISTANCIA_MAX_CM)
    pygame.draw.line(tela, VERDE_CLARO, (cx, cy), (vx, vy), 3)
    
    # Painel de informações na tela
    info_ang = fonte.render(f"Ângulo atual: {angulo_atual:3d}°", True, BRANCO)
    info_tempo = fonte.render(f"Tempo de resposta: {tempo_resposta_us:5d} µs", True, VERDE_CLARO)
    info_dist = fonte.render(f"Distância: {distancia_cm:5.1f} cm", True, BRANCO)

    tela.blit(info_ang, (25, 20))
    tela.blit(info_tempo, (25, 48))
    tela.blit(info_dist, (LARGURA - 260, 20))
    
    pygame.display.flip()
    relogio.tick(60)

ser.close()
pygame.quit()