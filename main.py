import math

start = (0,0)
cel = (19,19)
wolne = 0
sciana = 5
trasa = 3
rozmiar = 20


class Node:
    def __init__(self, x, y, g, rodzic=None):
        self.x = x
        self.y = y
        self.g = g
        self.rodzic = rodzic
        self.h = 0
        self.f = 0

def heurystyka(a, b):
    return math.sqrt((a[0] - b[0])**2 + (a[1] - b[1])**2)


def wczytajgrid(nazwa_pliku):
        grid = []
        try:
            with open(nazwa_pliku) as plik:
                for line in plik:
                    wiersz = []
                    elementy = line.split()
                    for i in elementy:
                        wiersz.append(int(i))
                    grid.append(wiersz)
        except FileNotFoundError:
            print("Nie znaleziono pliku")
            return None

        grid.reverse()
        return grid

def wyswietl_grid(grid):
    for wiersz in reversed(grid):
        line = " "
        for elem in wiersz:
            if elem == sciana: line += "5 "
            elif elem == trasa: line += "3 "
            elif elem == wolne: line += "0 "
            else:
                line += str(elem) + " "
        print(line)


def astar():
    grid = wczytajgrid("grid.txt")

    node_startowy = Node(start[0], start[1], 0)
    node_startowy.h = heurystyka(start, cel)
    node_startowy.f = node_startowy.g + node_startowy.h

    lista_otwarta = [node_startowy]
    lista_zamknieta = []
    node_ostatni = None
    meta = False

    while len(lista_otwarta) > 0:
        node = None
        for i in lista_otwarta:
            if node == None or i.f <= node.f:
                node = i

        if node == None:
            break

        lista_otwarta.remove(node)
        lista_zamknieta.append((node.x, node.y))

        if (node.x, node.y) == cel:
            meta = True
            node_ostatni = node
            break

        sasiedzi = [
            [node.x, node.y + 1],
            [node.x, node.y - 1],
            [node.x - 1, node.y],
            [node.x + 1, node.y],
        ]

        for i in sasiedzi:
            sx = i[0]
            sy = i[1]

            if sx < 0 or sx >= rozmiar or sy < 0 or sy >= rozmiar:
                continue

            if grid[sy][sx] == sciana:
                continue

            if (sx, sy) in lista_zamknieta:
                continue

            sg = node.g + 1
            sh = heurystyka((sx, sy), cel)
            sf = sg + sh

            w_otwartej = False
            for i in lista_otwarta:
                if i.x == sx and i.y == sy:
                    w_otwartej = True
                    if sg < i.g:
                        i.g = sg
                        i.f = sf
                        i.rodzic = node
                    break

            if not w_otwartej:
                nowy_node = Node(sx, sy, sg, node)
                nowy_node.h = sh
                nowy_node.f = sf
                lista_otwarta.append(nowy_node)

    if meta:
        powrot = node_ostatni
        while powrot != None:
            grid[powrot.y][powrot.x] = trasa
            powrot = powrot.rodzic

        wyswietl_grid(grid)
    else:
        print("Nie znaleziono drogi")



if __name__ == '__main__':
    astar()
    print("-----------------------")
    grid = wczytajgrid("grid.txt")
    wyswietl_grid(grid)







