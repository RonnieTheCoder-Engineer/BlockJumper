import pynput
from pynput.keyboard import Key, Controller, Listener
import time
import numpy as np
import sys
import os
import random

grid_size_x = 20
grid_size_y = 8

current_time = time.time()

lpt = 0

running = True
updated = True
dead = False
ticks = 0
old_settings = None
atl = 0

board_x = 2
board_y = 7

def on_press(key):
    global running, updated, board_x, board_y, dead, current_time, lpt, atl
    try:
        if not dead:
            if key.char == 'q':
                print("Have a nice day!")
                running = False
                return False 
    except AttributeError:
        if not dead:
            if key == Key.space:
                now = time.time()
                if now - lpt > 0.5:
                    if board_y == 7 and atl == 0:
                        board_y = 4
                        atl = 40
                        updated = True
                        lpt = now
                else:
                    pass
            elif key == Key.esc:
                print("Have a nice day!")
                running = False
                return False


listener = Listener(on_press = on_press)
listener.start()

os.system('clear' if os.name != 'nt' else 'cls')

sys.stdout.write("\033c")
sys.stdout.flush()

sys.stdout.write("\033[?25l")
sys.stdout.flush()

if os.name != 'nt':
    import termios
    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)
    new_settings = termios.tcgetattr(fd)
    new_settings[3] = new_settings[3] & ~termios.ECHO
    termios.tcsetattr(fd, termios.TCSADRAIN, new_settings)

if os.name == 'nt':
    os.system('echo off')
    import ctypes
    kernel32 = ctypes.windll.kernel32
    kernel32.SetConsoleMode(kernel32.GetStdHandle(-11), 7)
    os.system('mode con: cols = 30 lines=15')

variations = []

class MoveObj():
    def __init__(self):
        self.x = 19
        self.y = None
    def type1(self):
        self.y = 7
    def type2(self):
        self.y = 4
        

numbers = [1, 2]
chance = [65, 25]

obstacle_speed = 3

while running :
    if not dead:
        if atl > 0:
            atl -= 1
            if atl == 0:
                board_y = 7
                updated = True

        if len(variations) == 0:
            number = random.choices(numbers, weights=chance, k=1)[0]
            if number == 1:
                var1 = MoveObj()
                var1.type1()
                variations.append(var1)
            elif number == 2:
                var2 = MoveObj()
                var2.type2()
                variations.append(var2)
            updated = True

        if ticks % obstacle_speed == 0:
            for obj in variations:
                obj.x -= 1
                updated = True
        
        variations = [obj for obj in variations if obj.x >=0]
        
        if updated:
            grid = np.zeros((grid_size_y, grid_size_x))
            grid[board_y, board_x] = 1
            for obj in variations:
                y_level = obj.y
                x_pos = obj.x

                if 0 <= x_pos < grid_size_x:
                    grid[y_level, x_pos] = 2 
                

            output = "\033[H"
            for row in grid:
                row_string = ""
                for cell in row:
                    if cell == 1:
                        row_string += "\033[44m  \033[0m"
                    elif cell == 2:
                        row_string += "\033[41m  \033[0m"
                    elif cell == 0:
                        row_string += "・"
                output += row_string + "\n"

            sys.stdout.write(output)
            sys.stdout.flush()
            updated = False

            if board_y == obj.y and board_x == obj.x:
                dead = True
                output = "\033[H"
                for row in grid:
                    row_string = ""
                    for cell in row:
                        if cell == 1:
                            row_string += "\033[44m  \033[0m"
                        elif cell == 2:
                            row_string += "\033[41m  \033[0m"
                        elif cell == 0:
                            row_string += "・"
                    output += row_string + "\n"

                print("The End")
                     
                sys.stdout.write(output)
                sys.stdout.flush()
            
    time.sleep(0.025)
    ticks += 1

    if os.name == 'nt':
        import msvcrt
        while msvcrt.kbhit():
            msvcrt.getch()

listener.stop()
sys.stdout.write("\033[?25h") 
sys.stdout.flush()

if os.name == 'nt':
    import msvcrt
    while msvcrt.kbhit():
        msvcrt.getch()
    os.system('echo on')

else:
    termios.tcflush(sys.stdin, termios.TCIFLUSH)
    if old_settings is not None:
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)

