Wybierz jedno z poniższych zadań:

ZADANIE A:
Za pomocą dowolnych bibliotek w Python, C++ lub Javascript stwórz aplikację graficzną, w której wczytasz dostarczony plik zawierający chmurę punktów (pliki w formacie txt zawierające listę punktów w przestrzeni 3D ze współrzędnymi X, Y, Z). Wyświetl wizualizację wczytanej chmury punktów oraz oznacz kolorami punkty zgodnie z poniższymi wymaganiami:
- czerwony - punkty o współrzędnej Z < -1
- pomarańczowy - punkty o współrzędnej Z >= -1 i Z < 0.5
- zielony - pozostałe punkty

W aplikacji powinna być możliwość manipulacji chmurą punktów, czyli obracanie oraz przybliżanie. Zaimplementuj możliwość włączania i wyłączania oznaczeń kolorami (domyślnie punkty powinny mieć jednolity kolor).
Pamiętaj o przejrzystości kodu. Pod uwagę będą brane również walory estetyczne UI. Swoje rozwiązanie umieść w repozytorium na GitHubie. Opisz sposób uruchamiania rozwiązania w pliku README. 

Zadanie B:
Za pomocą dowolnych bibliotek w Python, C++ lub JavaScript stwórz aplikację graficzną wyświetlającą obraz z kamery lub dowolny wczytany plik video w formacie mp4 (wystarczy implementacja jednej z dwóch opcji). Aplikacja powinna mieć następujące funkcje: 
- zmiana przestrzeni barw (np. RGB na HSV, GRAY8 itp.)
- zmiana wyświetlanej rozdzielczości video
- nałożenie dwóch dowolnych filtrów na video
- nałożenie HUD na video (dowolny tekst, kształty, linie itp.)

Aplikacja powinna umożliwiać zastosowanie wszystkich powyższych funkcji podczas jednego uruchomienia.

Pamiętaj o przejrzystości kodu. Pod uwagę będą brane również walory estetyczne UI. Swoje rozwiązanie umieść w repozytorium na GitHubie. Opisz sposób uruchamiania rozwiązania w pliku README. 

============

buttony chyba a nie żadne docki ani toolbary - one są child od main window

qtgui.qpainter

rysowanie żeby zostawało mimo działania wideo

QtWidgets bo korzystam z widgetów, qimage do i/o na obrazach, qpixmap do wyświetlania obrazów

przesuwa pisak na początek?
zamiast remove i add to setRect/Ellipse/Line
przesuwanie i inne, dodać tekst
radio lub combo box
filtry dopracować, dobrze by je było dać przed scalowaniem
przy zmianie na 1080p błąd jakiś
zmienić combobox na przetwarzaniu wideo na checkbox 
powiększanie
============

create a new venv using python -m venv video_player
install necessary libraries using `pip -r requirements.txt`
run using `python main.py`
