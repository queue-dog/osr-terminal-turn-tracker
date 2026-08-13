#!/usr/bin/env python3

import os
import sys
import json
import curses
from curses import wrapper
from curses.textpad import Textbox, rectangle
import types
from types import SimpleNamespace
import time

# TODO: add multiple trackers for same light source

isFrozen = getattr(sys, 'frozen', False) # Check if we are already compiled
if isFrozen: 
    basePath = os.path.expanduser('~')
    configDir = os.path.join(basePath, '.terminal-turn-tracker')
    os.makedirs(configDir, exist_ok=True) # Make a directory for the CSV if there isn't one already
else:
    basePath = os.path.abspath('.')
    configDir = basePath # If we are in an IDE or not compiled, run in the local directory.

configPath = os.path.join(configDir, 'config.json') # Get the config file based on correct path

if not os.path.exists(configPath): # If the config isn't here, write it
    allVars = {
    "turnCount":0,
    "muLightTime":-1,
    "clLightTime":-1,
    "torchTime":-1,
    "lanternTime":-1,
    "potionTime":-1,
    "ignoreWanderingMonsters":False,
    "wmInterval":2,
    "ignoreRest":False,
    "restInterval":6
    }
    newConfig = json.dumps(allVars)
    newFile = open(configPath, 'w')
    newFile.write(newConfig)
    newFile.close()

with open(configPath, "r") as configFile:
    initialState = json.load(configFile)
    allVars = SimpleNamespace(**initialState)

def main(stdscr):
    curses.assume_default_colors(-1,-1)
    curses.curs_set(0)

    def addCenteredText(posY, text, *args):
        try:
            stdscr.addstr(scaledY + posY, scaledX - len(text) // 2, text, *args)
        except curses.error:
            pass
    
    def addRightText(posY, offset, text, *args):
        try:
            stdscr.addstr(scaledY + posY, maxX - offset - len(text), text, *args)
        except curses.error:
            pass
    
    def addLeftText(posY, offset, text, *args):
        try:
            stdscr.addstr(scaledY + posY, offset, text, *args)
        except curses.error:
            pass
    
    stdscr.border()
    stdscr.timeout(100)
    while True:
        maxY, maxX = stdscr.getmaxyx() # Get screen size. 
        scaledY = maxY // 2
        scaledX = maxX // 2
        if maxY < 6 or maxX < 40:
            stdscr.clear()
            stdscr.border()
            addCenteredText(0, "Window too small, please resize!")
            stdscr.refresh()
            stdscr.getch()
            time.sleep(0.1)
            continue
        key = stdscr.getch()
        addCenteredText(0, "Welcome to the Terminal Turn Tracker")
        addCenteredText(1, "By Quint Nigro, AKA queuedog")
        addCenteredText(3, "Press any key to continue...")
        stdscr.refresh()
        if key != -1:
            break
        else:
            pass
    stdscr.clear()

    global allVars

    Y_ALERT_POS = 12
    wanderMonsterPosY = False
    restPosY= False
    torchPosY = False
    lanternPosY = False
    muLightPosY = False
    clLightPosY = False
    potionPosY = False
    turnPosY = False
    
    while True:
        time.sleep(0.1)
        stdscr.clear()

        rightMax = len("Press the bracketed key for your desired option") # Some important variables

        stdscr.border()
        addLeftText(0, 5, "Press the bracketed key for your desired option", curses.A_UNDERLINE)
        addLeftText(2, 6, "Go to the next turn:")
        addLeftText(2, rightMax, "[n]")
        addLeftText(3, 6, "Ignite a torch:")
        addLeftText(3, rightMax, "[t]")
        addLeftText(4, 6, "Ignite a lantern:")
        addLeftText(4, rightMax, "[l]")
        addLeftText(5, 6, "Cast light:")
        addLeftText(5, rightMax, "[c]")
        addLeftText(6, 6, "Drink a potion of light:")
        addLeftText(6, rightMax, "[p]")
        addLeftText(7, 6, "Snuff out a light:")
        addLeftText(7, rightMax, "[s]")
        addLeftText(8, 6, "Go to options:")
        addLeftText(8, rightMax, "[o]")
        addLeftText(10, 6, "Press [esc] to quit")

        if (allVars.torchTime > -1 or allVars.lanternTime > -1 or allVars.clLightTime > -1 or allVars.muLightTime > -1 or allVars.potionTime > -1 or allVars.turnCount > 0):
            addLeftText(Y_ALERT_POS, 6, "Current state:", curses.A_UNDERLINE)
            if allVars.turnCount > 0:
                turnPosY = True
                addLeftText(Y_ALERT_POS + 2, 6, f"Turn {allVars.turnCount}")
            if wanderMonsterPosY == True:
                wanderCalc = 13
                for i in [turnPosY, wanderMonsterPosY]:
                    if i == True:
                       wanderCalc += 1
                addLeftText(wanderCalc, 6, "Check for wandering monsters!")
            if restPosY == True:
                restCalc = 13
                for i in [turnPosY, wanderMonsterPosY, restPosY]:
                    if i == True:
                       restCalc += 1
                addLeftText(restCalc, 6, "Party must rest this turn!")
            if allVars.torchTime > -1:
                torchCalc = 13
                for i in [turnPosY, wanderMonsterPosY, restPosY, torchPosY]:
                    if i == True:
                        torchCalc += 1
                addLeftText(torchCalc, 6, f"Torch turns: {allVars.torchTime}")
            if allVars.lanternTime > -1:
                lanternCalc = 13
                for i in [turnPosY, restPosY, wanderMonsterPosY, torchPosY, lanternPosY]:
                    if i == True:
                        lanternCalc += 1
                addLeftText(lanternCalc, 6, f"Lantern turns: {allVars.lanternTime}")
            if allVars.muLightTime > -1:
                muCalc = 13
                for i in [turnPosY, restPosY, wanderMonsterPosY, torchPosY, lanternPosY, muLightPosY]:
                    if i == True:
                        muCalc += 1
                addLeftText(muCalc, 6, f"Magic User light turns: {allVars.muLightTime}")
            if allVars.clLightTime > -1:
                clCalc = 13
                for i in [turnPosY, restPosY, wanderMonsterPosY, torchPosY, lanternPosY, muLightPosY, clLightPosY]:
                    if i == True:
                        clCalc += 1
                addLeftText(clCalc, 6, f"Cleric light turns: {allVars.clLightTime}")
            if allVars.potionTime > -1:
                potCalc = 13
                for i in [turnPosY, restPosY, wanderMonsterPosY, torchPosY, lanternPosY, muLightPosY, clLightPosY, potionPosY]:
                    if i == True:
                        potCalc += 1
                addLeftText(potCalc, 6, f"Potion turns remaining: {allVars.potionTime}")
        key = stdscr.getch()

        if key == -1:
            pass
        else:
            match key:
                case 78 | 110: # upper N or lower n
                    allVars.turnCount += 1 # As turnCount advances, each light timer counts down
                    if allVars.torchTime > -1:
                        allVars.torchTime -= 1
                        if allVars.torchTime == -1:
                            torchPosY = False
                    if allVars.lanternTime > -1:
                        allVars.lanternTime -= 1
                        if allVars.lanternTime == -1:
                            lanternPosY = False
                    if allVars.muLightTime > -1:
                        allVars.muLightTime -= 1
                        if allVars.muLightTime == -1:
                            muLightPosY = False
                    if allVars.clLightTime > -1:
                        allVars.clLightTime -= 1
                        if allVars.clLightTime == -1:
                            clLightPosY = False
                    if allVars.potionTime > -1:
                        allVars.potionTime -= 1
                        if allVars.potionTime == -1:
                            potionPosY = False
                    if allVars.turnCount % allVars.wmInterval == 0 and allVars.ignoreWanderingMonsters == False: # Check for monsters at the configured interval
                        wanderMonsterPosY = True
                    else:
                        wanderMonsterPosY = False
                    if allVars.turnCount % allVars.restInterval == 0 and allVars.ignoreRest == False: # Check rest requirements at the configured interval if rests are required
                        restPosY = True
                    else:
                        restPosY = False
                case 84 | 116: # upper T or lower t
                    allVars.torchTime = 6
                    torchPosY = True
                case 76 | 108: # upper L or lower l
                    allVars.lanternTime = 24
                    lanternPosY = True
                case 67 | 99: # upper C or lower c
                    while True:
                        stdscr.clear()
                        stdscr.border()
                        addLeftText(0, 5, "Please select which class is casting the spell", curses.A_UNDERLINE)
                        rightMax = len("Please select which class is casting the spell")
                        addLeftText(2, 6, "Cleric:")
                        addLeftText(2, rightMax, "[c]")
                        addLeftText(3, 6, "Magic User:")
                        addLeftText(3, rightMax, "[m]")
                        addLeftText(5, 6, "Press [q] to quit to the previous menu")
                        stdscr.refresh()
                        time.sleep(0.1)
                        
                        key = stdscr.getch()
                        
                        if key == -1:
                            pass
                        else:
                            match key:
                                case 67 | 99: # upper C or lower c
                                    allVars.clLightTime = 12
                                    clLightPosY = True
                                    addLeftText(7, 6, f"Cleric spell cast! {allVars.clLightTime} turns remaining.")
                                    stdscr.refresh()
                                    time.sleep(0.75)
                                    addLeftText(8, 6, "Press any button to continue")
                                    stdscr.refresh()
                                    while True:
                                        key = stdscr.getch()
                                        if key == -1:
                                            pass
                                        else:
                                            break
                                case 77 | 109: # upper M or lower m
                                    allVars.muLightTime = 6
                                    muLightPosY = True
                                    addLeftText(7, 6, f"Magic User spell cast! {allVars.muLightTime} turns remaining.")
                                    stdscr.refresh()
                                    time.sleep(0.75)
                                    addLeftText(8, 6, "Press any button to continue")
                                    stdscr.refresh()
                                    while True:
                                        key = stdscr.getch()
                                        if key == -1:
                                            pass
                                        else:
                                            break
                                case 81 | 113: # upper Q or lower q
                                    time.sleep(0.1)
                                    break
                                case _:
                                    addLeftText(7, 6, "Invalid option! Please try again.")
                                    stdscr.refresh()
                                    time.sleep(1)
                                    stdscr.clear()
                                    pass
                case 80 | 112: # upper P or lower p
                    while True:
                        stdscr.clear()
                        stdscr.border()
                        addLeftText(0, 5, "Press the bracketed key for your desired option", curses.A_UNDERLINE)
                        addLeftText(2, 6, "Type the result of the d6 roll")
                        addLeftText(2, rightMax, "[1-6]")
                        addLeftText(4, 6, "Press [q] to quit to the previous menu")
                        stdscr.refresh()
                        time.sleep(0.1)
                        key = stdscr.getch()
                        if key == -1:
                            pass
                        else:
                            match key:
                                case 49: # 1
                                    allVars.potionTime = 7
                                    potionPosY = True
                                    addLeftText(6, 6, f"Potion drank, {allVars.potionTime} turns remaining") 
                                    stdscr.refresh()
                                    time.sleep(1)
                                    stdscr.clear()
                                    break
                                case 50: # 2
                                    allVars.potionTime = 8
                                    potionPosY = True
                                    addLeftText(6, 6, f"Potion drank, {allVars.potionTime} turns remaining") 
                                    stdscr.refresh()
                                    time.sleep(1)
                                    stdscr.clear()
                                    break
                                case 51: # 3
                                    allVars.potionTime = 9
                                    potionPosY = True
                                    addLeftText(6, 6, f"Potion drank, {allVars.potionTime} turns remaining") 
                                    stdscr.refresh()
                                    time.sleep(1)
                                    stdscr.clear()
                                    break
                                case 52: # 4
                                    allVars.potionTime = 10
                                    potionPosY = True
                                    addLeftText(6, 6, f"Potion drank, {allVars.potionTime} turns remaining") 
                                    stdscr.refresh()
                                    time.sleep(1)
                                    stdscr.clear()
                                    break
                                case 53: # 5
                                    allVars.potionTime = 11
                                    potionPosY = True
                                    addLeftText(6, 6, f"Potion drank, {allVars.potionTime} turns remaining") 
                                    stdscr.refresh()
                                    time.sleep(1)
                                    stdscr.clear()
                                    break
                                case 54 : # 6
                                    allVars.potionTime = 12
                                    potionPosY = True
                                    addLeftText(6, 6, f"Potion drank, {allVars.potionTime} turns remaining") 
                                    stdscr.refresh()
                                    time.sleep(1)
                                    stdscr.clear()
                                    break
                                case 81 | 113: # upper Q or lower q
                                    time.sleep(0.1)
                                    break
                                case _:
                                    addLeftText(6, 6, "Not a valid option, please try again")
                                    stdscr.refresh()
                                    time.sleep(1)
                                    stdscr.clear()
                case 83 | 115: # upper S or lower s
                    while True:
                        stdscr.clear()
                        stdscr.border()
                        addLeftText(0, 5, "Press the bracketed key for your desired option", curses.A_UNDERLINE)
                        addLeftText(2, 6, "Snuff out torch:")
                        addLeftText(2, rightMax, "[t]")
                        addLeftText(3, 6, "Snuff out lantern:") 
                        addLeftText(3, rightMax, "[l]")
                        addLeftText(4, 6, "Snuff out cleric light spell:")
                        addLeftText(4, rightMax, "[c]")
                        addLeftText(5, 6, "Snuff out magic user light spell:")
                        addLeftText(5, rightMax, "[m]")
                        addLeftText(6, 6, "Snuff out potion:")
                        addLeftText(6, rightMax, "[p]")
                        addLeftText(8, 6, "Press [q] to quit to the previous menu")
                        stdscr.refresh()
                        
                        key = stdscr.getch()
                        if key == -1:
                            pass
                        else:
                            match key:
                                case 84 | 116: # upper T or lower t
                                    allVars.torchTime = -1
                                    torchPosY = False
                                    addLeftText(10, 6, "Torch snuffed out!")
                                    stdscr.refresh()
                                    time.sleep(1)
                                case 76 | 108: # upper L or lower l
                                    allVars.lanternTime = -1
                                    lanternPosY = False
                                    addLeftText(10, 6, "Lantern snuffed out!")
                                    stdscr.refresh()
                                    time.sleep(1)
                                case 67 | 99: # upper C or lower c
                                    allVars.clLightTime = -1
                                    clLightPosY = False
                                    addLeftText(10, 6, "Cleric light spell snuffed out!")
                                    stdscr.refresh()
                                    time.sleep(1)
                                case 77 | 109: # upper M or lower m
                                    allVars.muLightTime = -1
                                    muLightPosY = False
                                    addLeftText(10, 6, "Magic user light spell snuffed out!")
                                    stdscr.refresh()
                                    time.sleep(1)
                                case 80 | 112: # upper P or lower p
                                    allVars.potionTime = -1
                                    potionPosY = False
                                    addLeftText(10, 6, "Potion snuffed out!")
                                    stdscr.refresh()
                                    time.sleep(1)
                                case 81 | 113: # upper Q or lower q
                                    break
                                case _:
                                    pass
                case 79 | 111: # upper O or lower o
                    while True:
                        stdscr.clear()
                        stdscr.border()
                        addLeftText(0, 5, "Press the bracketed key for your desired option", curses.A_UNDERLINE)
                        addLeftText(2, 6, "Wandering monster settings:")
                        addLeftText(2, rightMax, "[w]")
                        addLeftText(4, 6, "Change rest settings:")
                        addLeftText(4, rightMax, "[c]")
                        addLeftText(3, 6, "Manually set light times:")
                        addLeftText(3, rightMax, "[l]")
                        addLeftText(5, 6, "Save the game:")
                        addLeftText(5, rightMax, "[s]")
                        addLeftText(6, 6, "Reset all trackers:")
                        addLeftText(6, rightMax, '[r]')
                        addLeftText(8, 6, "Press [q] to quit to the previous menu")
                        stdscr.refresh()
                        time.sleep(0.1)
                        
                        key = stdscr.getch()
                        if key == -1:
                            pass
                        else:
                            match key:
                                case 87 | 119: # upper W or lower w
                                    while True:
                                        stdscr.clear()
                                        stdscr.border()
                                        addLeftText(0, 5, "Press the bracketed key for your desired option", curses.A_UNDERLINE)
                                        addLeftText(2, 6, "Change wandering monster interval:")
                                        addLeftText(2, rightMax, "[i]")
                                        addLeftText(3, 6, "Toggle wandering monster checks:")
                                        addLeftText(3, rightMax, "[t]")
                                        addLeftText(5, 6, "Press [q] to quit to the previous menu")
                                        stdscr.refresh()
                                        time.sleep(0.1)

                                        key = stdscr.getch()
                                        if key == -1:
                                            pass
                                        else:
                                            match key:
                                                case 73 | 105: # upper I or lower i
                                                    addLeftText(7, 6, "Type your desired interval and press enter:")
                                                    stdscr.border()
                                                    stdscr.refresh()
                                                    stdscr.move(scaledY + 9, 6)
                                                    curses.echo()
                                                    stdscr.timeout(-1)
                                                    tempInterval = stdscr.getstr().decode(encoding="utf-8")
                                                    errorOccurred = False
                                                    stdscr.timeout(100)
                                                    curses.noecho()
                                                    time.sleep(0.1)
                                                    try:
                                                        tempIntervalInt = int(tempInterval)
                                                    except ValueError:
                                                        addLeftText(8, 6, "Not a number, please try again")
                                                        stdscr.refresh()
                                                        time.sleep(1)
                                                        stdscr.clear()
                                                        errorOccurred = True
                                                        pass
                                                    if errorOccurred == False:
                                                        allVars.wmInterval = tempIntervalInt
                                                        addLeftText(8, 6, f"Wandering monster interval set to: {allVars.wmInterval}")
                                                        stdscr.refresh()
                                                        time.sleep(1)
                                                case 84 | 116: # upper T or lower t
                                                    if allVars.ignoreWanderingMonsters == False:
                                                        allVars.ignoreWanderingMonsters = True
                                                        wanderMonsterPosY = False
                                                        addLeftText(8, 6, "Wandering monster checks disabled!")
                                                        stdscr.refresh()
                                                        time.sleep(1)
                                                        stdscr.clear()
                                                        pass
                                                    else:
                                                        allVars.ignoreWanderingMonsters = False
                                                        addLeftText(8, 6, "Wandering monster checks enabled!")
                                                        stdscr.refresh()
                                                        time.sleep(1)
                                                        stdscr.clear()
                                                        pass
                                                case 81 | 113: # upper Q or lower q
                                                    break
                                                case _:
                                                    pass
                                case 67 | 99: # upper C or lower c
                                    while True:
                                        stdscr.clear()
                                        stdscr.border()
                                        addLeftText(0, 5, "Press the bracketed key for your desired option", curses.A_UNDERLINE)
                                        addLeftText(2, 6, "Change resting interval:")
                                        addLeftText(2, rightMax, "[i]")
                                        addLeftText(3, 6, "Toggle rest requirements:")
                                        addLeftText(3, rightMax, "[t]")
                                        addLeftText(5, 6, "Press [q] to quit to the previous menu")
                                        stdscr.refresh()
                                        time.sleep(0.1) 
                                        
                                        key = stdscr.getch()
                                        if key == -1:
                                            pass
                                        else:
                                            match key:
                                                case 73 | 105: # upper I or lower i
                                                    addLeftText(8, 6, "Type your desired interval and press enter:")
                                                    stdscr.border()
                                                    stdscr.refresh()
                                                    stdscr.move(scaledY + 10, 6)
                                                    curses.echo()
                                                    stdscr.timeout(-1)
                                                    tempInterval = stdscr.getstr().decode(encoding="utf-8")
                                                    errorOccurred = False
                                                    stdscr.timeout(100)
                                                    curses.noecho()
                                                    time.sleep(0.1)
                                                    try:
                                                        tempIntervalInt = int(tempInterval)
                                                    except ValueError:
                                                        addLeftText(10, 6, "Not a number, please try again")
                                                        stdscr.refresh()
                                                        time.sleep(1)
                                                        stdscr.clear()
                                                        errorOccurred = True
                                                        pass
                                                    if errorOccurred == False:
                                                        allVars.restInterval = tempIntervalInt
                                                        addLeftText(10, 6, f"Rest interval set to {allVars.restInterval}")
                                                        stdscr.refresh()
                                                        time.sleep(1)
                                                case 84 | 116: # upper T or lower t
                                                    if allVars.ignoreRest == False:
                                                        allVars.ignoreRest = True
                                                        restPosY = False
                                                        addLeftText(8, 6, "Rest prompts disabled!")
                                                        stdscr.refresh()
                                                        time.sleep(1)
                                                        stdscr.clear()
                                                        pass
                                                    else:
                                                        allVars.ignoreRest = False
                                                        addLeftText(8, 6, "Rest prompts enabled!")
                                                        stdscr.refresh()
                                                        time.sleep(1)
                                                        stdscr.clear()
                                                        pass
                                                case 81 | 113: # upper Q or lower q
                                                    break
                                                case _:
                                                    pass
                                case 76 | 108: # upper L or lower l
                                    while True:
                                        stdscr.clear()
                                        stdscr.border()
                                        addLeftText(0, 5, "Press the bracketed key for your desired option", curses.A_UNDERLINE)
                                        addLeftText(2, 6, "Change torch time:")
                                        addLeftText(2, rightMax, "[t]")
                                        addLeftText(3, 6, "Change lantern time:") 
                                        addLeftText(3, rightMax, "[l]")
                                        addLeftText(4, 6, "Change cleric light time:")
                                        addLeftText(4, rightMax, "[c]")
                                        addLeftText(5, 6, "Change magic user light time:")
                                        addLeftText(5, rightMax, "[m]")
                                        addLeftText(6, 6, "Change potion time:")
                                        addLeftText(6, rightMax, "[p]")
                                        addLeftText(8, 6, "Press [q] to quit to the previous menu")
                                        stdscr.refresh()
                                        time.sleep(0.1)
                                    
                                        key = stdscr.getch()
                                        if key == -1:
                                            pass
                                        else:
                                            match key:
                                                case 84 | 116: # upper T or lower t
                                                    addLeftText(10, 6, "Type the torch turns remaining and press enter:")
                                                    stdscr.border()
                                                    stdscr.refresh()
                                                    stdscr.move(scaledY + 11, 6)
                                                    curses.echo()
                                                    stdscr.timeout(-1)
                                                    tempTime = stdscr.getstr().decode(encoding="utf-8")
                                                    errorOccurred = False
                                                    stdscr.timeout(100)
                                                    curses.noecho()
                                                    time.sleep(0.1)
                                                    try:
                                                        tempTimeInt = int(tempTime)
                                                    except ValueError:
                                                        addLeftText(11, 6, "Not a number, please try again")
                                                        stdscr.refresh()
                                                        time.sleep(1)
                                                        stdscr.clear()
                                                        errorOccurred = True
                                                        pass
                                                    if errorOccurred == False:
                                                        allVars.torchTime = tempTimeInt
                                                        addLeftText(11, 6, f"Torch time set to: {allVars.torchTime}")
                                                        stdscr.refresh()
                                                        time.sleep(1)
                                                        if allVars.torchTime == -1:
                                                            torchPosY = False
                                                        elif allVars.torchTime > -1:
                                                            torchPosY = True
                                                        pass
                                                case 76 | 108: # upper L or lower l
                                                    addLeftText(10, 6, "Type the lantern turns remaining and press enter:")
                                                    stdscr.border()
                                                    stdscr.refresh()
                                                    stdscr.move(scaledY + 11, 6)
                                                    curses.echo()
                                                    stdscr.timeout(-1)
                                                    tempTime = stdscr.getstr().decode(encoding="utf-8")
                                                    errorOccurred = False
                                                    stdscr.timeout(100)
                                                    curses.noecho()
                                                    time.sleep(0.1)
                                                    try:
                                                        tempTimeInt = int(tempTime)
                                                    except ValueError:
                                                        addLeftText(11, 6, "Not a number, please try again")
                                                        stdscr.refresh()
                                                        time.sleep(1)
                                                        stdscr.clear()
                                                        errorOccurred = True
                                                        pass
                                                    if errorOccurred == False:
                                                        allVars.lanternTime = tempTimeInt
                                                        addLeftText(11, 6, f"Lantern time set to: {allVars.lanternTime}")
                                                        stdscr.refresh()
                                                        time.sleep(1)
                                                        if allVars.lanternTime == -1:
                                                            lanternPosY = False
                                                        elif allVars.lanternPosY > -1:
                                                            lanternPosY = True
                                                        pass
                                                case 67 | 99: # upper C or lower c
                                                    addLeftText(10, 6, "Type the cleric light turns remaining and press enter:")
                                                    stdscr.border()
                                                    stdscr.refresh()
                                                    stdscr.move(scaledY + 11, 6)
                                                    curses.echo()
                                                    stdscr.timeout(-1)
                                                    tempTime = stdscr.getstr().decode(encoding="utf-8")
                                                    errorOccurred = False
                                                    stdscr.timeout(100)
                                                    curses.noecho()
                                                    time.sleep(0.1)
                                                    try:
                                                        tempTimeInt = int(tempTime)
                                                    except ValueError:
                                                        addLeftText(11, 6, "Not a number, please try again")
                                                        stdscr.refresh()
                                                        time.sleep(1)
                                                        stdscr.clear()
                                                        errorOccurred = True
                                                        pass
                                                    if errorOccurred == False:
                                                        allVars.clLightTime = tempTimeInt
                                                        addLeftText(11, 6, f"Cleric light time set to: {allVars.clLightTime}")
                                                        stdscr.refresh()
                                                        time.sleep(1)
                                                        if allVars.clLightTime == -1:
                                                            clLightPosY = False
                                                        elif allVars.clLightTime > -1:
                                                            clLightPosY = True
                                                        pass
                                                case 77 | 109: # upper M or lower m
                                                    addLeftText(10, 6, "Type the magic user light turns remaining and press enter:")
                                                    stdscr.border()
                                                    stdscr.refresh()
                                                    stdscr.move(scaledY + 11, 6)
                                                    curses.echo()
                                                    stdscr.timeout(-1)
                                                    tempTime = stdscr.getstr().decode(encoding="utf-8")
                                                    errorOccurred = False
                                                    stdscr.timeout(100)
                                                    curses.noecho()
                                                    time.sleep(0.1)
                                                    try:
                                                        tempTimeInt = int(tempTime)
                                                    except ValueError:
                                                        addLeftText(11, 6, "Not a number, please try again")
                                                        stdscr.refresh()
                                                        time.sleep(1)
                                                        stdscr.clear()
                                                        errorOccurred = True
                                                        pass
                                                    if errorOccurred == False:
                                                        allVars.muLightTime = tempTimeInt
                                                        addLeftText(11, 6, f"Magic user light time set to: {allVars.muLightTime}")
                                                        stdscr.refresh()
                                                        time.sleep(1)
                                                        if allVars.muLightTime == -1:
                                                            muLightPosY = False
                                                        if allVars.muLightTime > -1:
                                                            muLightPosY = True
                                                        pass
                                                case 80 | 112: # upper P or lower p
                                                    addLeftText(10, 6, "Type the potion turns remaining and press enter:")
                                                    stdscr.border()
                                                    stdscr.refresh()
                                                    stdscr.move(scaledY + 11, 6)
                                                    curses.echo()
                                                    stdscr.timeout(-1)
                                                    tempTime = stdscr.getstr().decode(encoding="utf-8")
                                                    errorOccurred = False
                                                    stdscr.timeout(100)
                                                    curses.noecho()
                                                    time.sleep(0.1)
                                                    try:
                                                        tempTimeInt = int(tempTime)
                                                    except ValueError:
                                                        addLeftText(11, 6, "Not a number, please try again")
                                                        stdscr.refresh()
                                                        time.sleep(1)
                                                        stdscr.clear()
                                                        errorOccurred = True
                                                        pass
                                                    if errorOccurred == False:
                                                        allVars.potionTime = tempTimeInt
                                                        addLeftText(11, 6, f"Potion time set to: {allVars.potionTime}")
                                                        stdscr.refresh()
                                                        time.sleep(1)
                                                        if allVars.potionTime == -1:
                                                            potionPosY = False
                                                        elif allVars.potionTime > -1:
                                                            potionPosY = True
                                                        pass
                                                case 81 | 113: # upper Q or lower q
                                                    break
                                case 83 | 115: # upper S or lower s
                                    writeState = json.dumps(vars(allVars))
                                    with open(configPath, "w") as writeFile:
                                        writeFile.write(writeState)
                                        writeFile.close()
                                    addLeftText(10, 6, "Running state saved!")
                                    stdscr.refresh()
                                    time.sleep(1)
                                    pass
                                case 82 | 114: # upper R or lower r
                                    allVars = SimpleNamespace(**{
                                        "turnCount":0,
                                        "muLightTime":-1,
                                        "clLightTime":-1,
                                        "torchTime":-1,
                                        "lanternTime":-1,
                                        "potionTime":-1,
                                        "ignoreWanderingMonsters":False,
                                        "wmInterval":2,
                                        "ignoreRest":False,
                                        "restInterval":6
                                        })
                                    addLeftText(10, 6, "All variables reset!")
                                    stdscr.refresh()
                                    time.sleep(1)
                                    pass
                                case 81 | 113: # upper Q or lower q
                                    break
                                case _:
                                    pass
                case 27: # escape
                    stdscr.clear()
                    addCenteredText(0, "Goodbye!")
                    stdscr.refresh()
                    time.sleep(1)
                    break
                case _:
                    pass
        time.sleep(0.1)
        stdscr.refresh()
curses.wrapper(main)