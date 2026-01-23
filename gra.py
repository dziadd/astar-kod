import pygame
import math
import sys
import time
import random
import os

# --- KONFIGURACJA ---
SZEROKOSC_OKNA = 800
WYSOKOSC_OKNA = 800
ROZMIAR_SIATKI = 20  # Siatka 20x20
WIELKOSC_KAFELKA = SZEROKOSC_OKNA // ROZMIAR_SIATKI

# Czy (0,0) ma być na dole? (True = układ kartezjański, False = układ ekranowy)
ODWROC_Y = True

# KOLORY (R, G, B)
KOLOR_TLO = (255, 255, 255)
KOLOR_SCIANA = (50, 50, 50)  # Ciemnoszary
KOLOR_START = (0, 255, 0)  # Zielony
KOLOR_CEL = (255, 0, 0)  # Czerwony
KOLOR_OTWARTA = (100, 200, 255)  # Jasnoniebieski
KOLOR_ZAMKNIETA = (255, 165, 0)  # Pomarańczowy
KOLOR_TRASA = (128, 0, 128)  # Fioletowy
KOLOR_SASIEDZI = (255, 255, 0)  # Żółty (błysk przy sprawdzaniu)
KOLOR_SIATKI = (200, 200, 200)

# WARTOŚCI
WOLNE = 0
SCIANA = 5
TRASA = 3

start = (0, 0)
cel = (19, 19)


class Node:
    def __init__(self, x, y, g, rodzic=None):
        self.x = x
        self.y = y
        self.g = g
        self.rodzic = rodzic
        self.h = 0
        self.f = 0


def heuristic(a, b):
    return math.sqrt((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2)


# --- FUNKCJE POMOCNICZE ---
def stworz_losowy_grid(rozmiar):
    grid = []
    for y in range(rozmiar):
        wiersz = []
        for x in range(rozmiar):
            if random.random() < 0.2 and (x, y) != start and (x, y) != cel:
                wiersz.append(SCIANA)
            else:
                wiersz.append(WOLNE)
        grid.append(wiersz)
    return grid


def wczytaj_lub_stworz_grid():
    nazwa_pliku = "grid.txt"
    grid = []

    if os.path.exists(nazwa_pliku):
        try:
            with open(nazwa_pliku) as plik:
                for line in plik:
                    wiersz = []
                    elementy = line.split()
                    for i in elementy:
                        wiersz.append(int(i))
                    grid.append(wiersz)
            # Przywracamy reverse, aby wiersz 0 z pliku był "na dole" logicznym
            if ODWROC_Y:
                grid.reverse()
            return grid
        except:
            pass  # Jeśli błąd, zrób losowy

    print("Generuję losową mapę...")
    return stworz_losowy_grid(ROZMIAR_SIATKI)


# --- KLUCZOWA FUNKCJA PRZELICZAJĄCA WSPÓŁRZĘDNE ---
def daj_prostokat(x, y):
    """
    Zamienia współrzędne logiczne (x,y) na prostokąt do narysowania na ekranie.
    Jeśli ODWROC_Y jest True, y=0 będzie na dole ekranu.
    """
    screen_x = x * WIELKOSC_KAFELKA

    if ODWROC_Y:
        # Odwracamy Y: (0,0) ląduje na dole
        screen_y = (ROZMIAR_SIATKI - 1 - y) * WIELKOSC_KAFELKA
    else:
        # Standard Pygame: (0,0) ląduje na górze
        screen_y = y * WIELKOSC_KAFELKA

    return (screen_x, screen_y, WIELKOSC_KAFELKA, WIELKOSC_KAFELKA)


# --- FUNKCJE RYSOWANIA ---
def rysuj_okno(win, grid, lista_otwarta, lista_zamknieta, aktualny_sasiad=None, trasa_finalna=None):
    win.fill(KOLOR_TLO)

    # Rysowanie kafelków
    for y in range(len(grid)):
        for x in range(len(grid[y])):
            rect = daj_prostokat(x, y)

            if grid[y][x] == SCIANA:
                pygame.draw.rect(win, KOLOR_SCIANA, rect)
            elif (x, y) == start:
                pygame.draw.rect(win, KOLOR_START, rect)
            elif (x, y) == cel:
                pygame.draw.rect(win, KOLOR_CEL, rect)
            elif (x, y) in lista_zamknieta:
                pygame.draw.rect(win, KOLOR_ZAMKNIETA, rect)

    # Rysowanie listy otwartej
    for node in lista_otwarta:
        if (node.x, node.y) != start and (node.x, node.y) != cel:
            rect = daj_prostokat(node.x, node.y)
            pygame.draw.rect(win, KOLOR_OTWARTA, rect)

    # Rysowanie aktualnego sąsiada (animacja)
    if aktualny_sasiad:
        rect = daj_prostokat(aktualny_sasiad[0], aktualny_sasiad[1])
        pygame.draw.rect(win, KOLOR_SASIEDZI, rect)

    # Rysowanie trasy
    if trasa_finalna:
        for (tx, ty) in trasa_finalna:
            if (tx, ty) != start and (tx, ty) != cel:
                rect = daj_prostokat(tx, ty)
                pygame.draw.rect(win, KOLOR_TRASA, rect)

    # Siatka (linie)
    for i in range(ROZMIAR_SIATKI + 1):
        # Linie pionowe
        pygame.draw.line(win, KOLOR_SIATKI, (i * WIELKOSC_KAFELKA, 0), (i * WIELKOSC_KAFELKA, WYSOKOSC_OKNA))
        # Linie poziome
        pygame.draw.line(win, KOLOR_SIATKI, (0, i * WIELKOSC_KAFELKA), (SZEROKOSC_OKNA, i * WIELKOSC_KAFELKA))

    pygame.display.update()


def astar_wizualizacja(win, grid):
    rozmiar = len(grid)
    node_startowy = Node(start[0], start[1], 0)
    node_startowy.h = heuristic(start, cel)
    node_startowy.f = node_startowy.g + node_startowy.h

    lista_otwarta = [node_startowy]
    lista_zamknieta = []
    trasa_do_wyswietlenia = []

    node_ostatni = None
    meta = False

    while len(lista_otwarta) > 0:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit();
                sys.exit()

        node = None
        for i in lista_otwarta:
            if node == None or i.f < node.f:
                node = i

        if node == None: break

        lista_otwarta.remove(node)
        lista_zamknieta.append((node.x, node.y))

        rysuj_okno(win, grid, lista_otwarta, lista_zamknieta)

        if (node.x, node.y) == cel:
            meta = True
            node_ostatni = node
            break

        # Definicja sąsiadów
        sasiedzi_kordy = [
            (node.x, node.y + 1), (node.x, node.y - 1),
            (node.x - 1, node.y), (node.x + 1, node.y)
        ]

        for sx, sy in sasiedzi_kordy:
            # Pokaż "myślenie" na żółto
            rysuj_okno(win, grid, lista_otwarta, lista_zamknieta, aktualny_sasiad=(sx, sy))
            time.sleep(0.005)  # Szybkość animacji

            if sx < 0 or sx >= rozmiar or sy < 0 or sy >= rozmiar: continue
            if grid[sy][sx] == SCIANA: continue
            if (sx, sy) in lista_zamknieta: continue

            sg = node.g + 1
            sh = heuristic((sx, sy), cel)
            sf = sg + sh

            w_otwartej = False
            for i in lista_otwarta:
                if i.x == sx and i.y == sy:
                    w_otwartej = True
                    if sg < i.g:
                        i.g = sg;
                        i.f = sf;
                        i.rodzic = node
                    break

            if not w_otwartej:
                nowy_node = Node(sx, sy, sg, node)
                nowy_node.h = sh;
                nowy_node.f = sf
                lista_otwarta.append(nowy_node)

    if meta:
        powrot = node_ostatni
        while powrot:
            trasa_do_wyswietlenia.append((powrot.x, powrot.y))
            rysuj_okno(win, grid, [], lista_zamknieta, trasa_finalna=trasa_do_wyswietlenia)
            time.sleep(0.05)
            powrot = powrot.rodzic
        print(f"Dotarto do celu! Długość trasy: {len(trasa_do_wyswietlenia)}")
    else:
        print("Nie znaleziono drogi")


def main():
    pygame.init()
    win = pygame.display.set_mode((SZEROKOSC_OKNA, WYSOKOSC_OKNA))
    pygame.display.set_caption("Wizualizacja A* (Start=Lewy Dół, Cel=Prawy Góra)")

    grid = wczytaj_lub_stworz_grid()

    # Ustawienie startu i celu na mapie (żeby nie było tam ścian)
    grid[start[1]][start[0]] = WOLNE
    grid[cel[1]][cel[0]] = WOLNE

    astar_wizualizacja(win, grid)

    run = True
    while run:
        for event in pygame.event.get():
            if event.type == pygame.QUIT: run = False
    pygame.quit()


if __name__ == '__main__':
    main()