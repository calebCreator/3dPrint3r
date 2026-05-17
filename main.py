#!/usr/bin/env pybricks-micropython
from pybricks.hubs import EV3Brick
from pybricks.ev3devices import (Motor, TouchSensor, ColorSensor,
                                 InfraredSensor, UltrasonicSensor, GyroSensor)
import pybricks.nxtdevices as nxt
from pybricks.parameters import Port, Stop, Direction, Button, Color
from pybricks.tools import wait, StopWatch, DataLog
from pybricks.robotics import DriveBase
from pybricks.media.ev3dev import SoundFile, ImageFile

import time, math, os, glob

"""
Run this code in a separtate file to get the list of all of the files

import os

path = "C:\\Users\\caleb\\OneDrive\\Desktop\\3D_PRINT3R\\gcode"
files = os.listdir(path)
print(files)


"""


# This program requires LEGO EV3 MicroPython v2.0 or higher.
# Click "Open user guide" on the EV3 extension tab for more information.


"""
BED SIZE: 50.7 x 53 x 25.5   (MM)
           x      y     z


0,0 should be in the bottom left




G1 X1 Y1 Z1 F1

G1 = Print and move
G0 = Move no print
X1 = X position (1 changes to number)
Y1 = Y position (1 changes to number)
Z1 = Z position (1 changes to number)
F1 = Speed
"""


EXTRUSION_WAIT_TIME = 0.6
RETRACTION_TIME = 0.6

#The travel distance in mm of each axis 
X_SIZE = 8*11
Y_SIZE = 8*10
Z_SIZE = 49

#The number of degrees each axis motor needs to turn to move one mm
X_DEGREES_PER_MM = 6.15
Y_DEGREES_PER_MM = 123
Z_DEGREES_PER_MM = 123

#The ports that all the motors are plugged into
X_PORT = Port.C
Y_PORT = Port.A
Z_PORT = Port.B
EXTRUDER_PORT = Port.D

X_SWITCH_PORT = Port.S1
Y_SWITCH_PORT = Port.S4
Z_SWITCH_PORT = Port.S2
#EXTRUDER_SWITCH_PORT = Port.S4

#Is the axis inverted?
X_INVERTED = False
Y_INVERTED = False
Z_INVERTED = False

#The side that the limit swich is on (1 = Away from 0, -1 = 0)
X_LIMIT_SIDE = -1
Y_LIMIT_SIDE = -1
Z_LIMIT_SIDE = -1

#Set the initialization values based on where the limit switch is located

if X_LIMIT_SIDE == -1:
    X_INIT = 0
    xPos = 0
else:
    X_INIT = X_SIZE*X_DEGREES_PER_MM
    xPos = X_SIZE

if Y_LIMIT_SIDE == -1:
    Y_INIT = 0
    yPos = 0
else:
    Y_INIT = Y_SIZE*Y_DEGREES_PER_MM
    yPos = Y_SIZE

if Z_LIMIT_SIDE == -1:
    Z_INIT = 0
    zPos = 0 
else:
    Z_INIT = Z_SIZE*Z_DEGREES_PER_MM
    zPos = Z_SIZE


#Settup commands
degreePerMMTest = False
extruderTest = False



# Create your objects here.
ev3 = EV3Brick()
if X_INVERTED:
    xMotor = Motor(X_PORT, positive_direction=Direction.COUNTERCLOCKWISE)
else:
    xMotor = Motor(X_PORT)

if Y_INVERTED:
    yMotor = Motor(Y_PORT, positive_direction=Direction.COUNTERCLOCKWISE)
else:
    yMotor = Motor(Y_PORT)

if Z_INVERTED:
    zMotor = Motor(Z_PORT, positive_direction=Direction.COUNTERCLOCKWISE)
else:
    zMotor = Motor(Z_PORT)



extruder = Motor(EXTRUDER_PORT)
try:
    eSwitch = TouchSensor(EXTRUDER_SWITCH_PORT)
except:
    doNothing = True

xSwitch = nxt.TouchSensor(X_SWITCH_PORT)
ySwitch = TouchSensor(Y_SWITCH_PORT)
zSwitch = nxt.TouchSensor(Z_SWITCH_PORT)

extruderActivationAngle = 200

#Extruder constants
EXTRUDE = 0
RETRACT = 55
OFF = 30


#Reset
def reset():
    global extruderActivationAngle
    
    #Reset Z
    while zSwitch.pressed():
        zMotor.run(-500*Z_LIMIT_SIDE)
    while not zSwitch.pressed():
        zMotor.run(500*Z_LIMIT_SIDE)
    zMotor.stop()
    if degreePerMMTest:
        print("Z Offset: " + str(zMotor.angle()))
        print("Z Degrees Per mm: " + str(zMotor.angle()/Z_SIZE))
    zMotor.reset_angle(Z_INIT)


    #Reset X
    while xSwitch.pressed():
        xMotor.run(-50*X_LIMIT_SIDE)
    while not xSwitch.pressed():
        xMotor.run(50*X_LIMIT_SIDE)
    xMotor.stop()
    
    #xMotor.run_until_stalled(500,then=Stop.HOLD)
    if degreePerMMTest:
        print("X Offset: " + str(xMotor.angle()))
        print("X Degrees Per mm: " + str(xMotor.angle()/X_SIZE))
    xMotor.reset_angle(X_INIT)
    

    #Reset Y
    while ySwitch.pressed():
        yMotor.run(-500*Y_LIMIT_SIDE)
    while not ySwitch.pressed():
        yMotor.run(500*Y_LIMIT_SIDE)
    yMotor.stop()
    if degreePerMMTest:
        print("Y Offset: " + str(yMotor.angle()))
        print("Y Degrees Per mm: " + str(yMotor.angle()/Y_SIZE))
    yMotor.reset_angle(Y_INIT)
    
    

    

    #Reset Extruder
    try:
        while not eSwitch.pressed():
            extruder.run(40)
        if extruderTest:
            extruder.stop()
            extruderActivationAngle = extruder.angle()
            print("extruderActivationAngle: " + str(extruderActivationAngle))
        while eSwitch.pressed():
            extruder.run(-40)
        extruder.stop()
        extruder.reset_angle(0)
        extruderTo(OFF)
    except:
        extruder.run_until_stalled(-40, then=Stop.HOLD, duty_limit=None)
        extruder.reset_angle(0)
        extruderTo(OFF)

    goto(0, 0, Z_SIZE)

extruding = False

def extruderTo(position):
    global extruding
    message("Extruding")
    if position == EXTRUDE:
        extruding = True
    elif position == OFF:
        extruding = False
    extruder.run_target(100, position, then=Stop.COAST, wait=True)
    #time.sleep(EXTRUSION_WAIT_TIME)
    message("Not extruding")
    """
    global extruding
    if not extruding:
        extruder.run_angle(500, -60, then=Stop.HOLD, wait=True)
        extruding = True
        time.sleep(0.1)
        extruder.run_angle(500, 60, then=Stop.HOLD, wait=True)
    """


def goto(x,y,z,speed=1000):
    global xPos, yPos, zPos


    #print("Goto")
    #Will only execulte if inside build volume
    if x <= X_SIZE and y <= Y_SIZE and z <= Z_SIZE and x >= 0 and y >= 0 and z >= 0:
        #print("GO")
        
        
        xDisplacement = abs(xPos-x)
        yDisplacement = abs(yPos-y)
        zDisplacement = abs(zPos-z)

        xPos, yPos, zPos = x, y, z
        
        speed = 1000
        distance = math.sqrt((xDisplacement*xDisplacement)+(yDisplacement*yDisplacement))
        if(distance > 0):
            xSpeed = xDisplacement/distance*speed
            ySpeed = yDisplacement/distance*speed
        else:
            xSpeed = 0
            ySpeed = 0
        zSpeed = speed

        xSpeed *= X_DEGREES_PER_MM/Y_DEGREES_PER_MM
        #print(maxDisplacement)
        
        #Round to the nearest hundreth
        xSpeed = math.ceil(xSpeed)#int(xSpeed*100)/100
        ySpeed = math.ceil(ySpeed)#int(ySpeed*100)/100
        zSpeed = math.ceil(zSpeed)#int(zSpeed*100)/100

        print("going to: " + str(z))
        x *= X_DEGREES_PER_MM
        y *= Y_DEGREES_PER_MM
        z *= Z_DEGREES_PER_MM

        if xSpeed > 0:
            xMotor.run_target(xSpeed,x,then=Stop.HOLD,wait=False)
        if ySpeed > 0:
            #print(ySpeed)
            #print(y)
            yMotor.run_target(ySpeed,y,then=Stop.HOLD,wait=False)
        if zSpeed > 0:
            zMotor.run_target(zSpeed,z,then=Stop.HOLD,wait=False)
        count = 0
        message("Motor Wait")
        while abs(int(xMotor.angle()) - int(x)) > X_DEGREES_PER_MM or abs(int(yMotor.angle()) - int(y)) > Y_DEGREES_PER_MM or abs(int(zMotor.angle()) - int(z)) > Z_DEGREES_PER_MM and count < 200:
            time.sleep(0.1)
            count += 1
            #print("stuck")
            pass
        print("went to: " + str(zMotor.angle()))
        message("Not Waiting")

def process(g, x, y, z, f=1000, e=False):
    #E is the the ammount of material extruded 
    #F is the speed in mm/min
    #X, Y, Z are the coodinates

    global extruding
    #print("process")
    global goto, extruderTo, prevF, prevX, prevY, prevZ
    #print(g)
    print(movementMode)
    if g == "G0":
        if extruding:
            extruderTo(OFF)

        if movementMode == "Absolute":
            print("movin abs")
            goto(x,y,z,speed=1000)
        elif movementMode == "Relative":
            print("movin rel")
            goto(xPos + x, yPos + y,zPos +z,speed=1000)

    elif g == "G1":
        if not extruding:
            extruderTo(EXTRUDE)
        if movementMode == "Absolute":
            print("movin abs")
            goto(x,y,z,speed=1000)
        elif movementMode == "Relative":
            print("movin rel")
            goto(xPos + x, yPos + y,zPos +z,speed=1000)

    else:
        print("Not a valid g-code command!")
    prevF = f
    prevX = x
    prevY = y
    prevZ = z

def error(message):
    print(message)
    for i in range(3):
        time.sleep(0.1)
        ev3.speaker.beep()

def message(message):
    ev3.screen.draw_box(0, 120, 200, 100, r=0, fill=True, color=Color.WHITE)
    ev3.screen.draw_text(0, 100, message, text_color=Color.BLACK)


def UI():
    
    while True:
        mode = menu(["Extruder", "Movement", "Print"])
    
        if mode == "Extruder":
            while True:
                selection = menu(["Extrude", "Off", "Retract"])
                
                #Exit
                if selection == "back":
                    break
                
                #Make the extruder go
                if selection == "Extrude":
                    extruderTo(EXTRUDE)
                elif selection == "Off":
                    extruderTo(OFF)
                else:
                    extruderTo(RETRACT)

        if mode == "Movement":
            while True:
                selection = menu(["X +", "X -", "Y +", "Y -", "Z +", "Z -"])
                
                STEP_SIZE  = 2

                #Exit
                if selection == "back":
                    break
                
                #Make the extruder go
                if selection == "X +":
                    goto(xPos + STEP_SIZE, yPos, zPos)
                elif selection == "X -":
                    goto(xPos - STEP_SIZE, yPos, zPos)

                elif selection == "Y +":
                    goto(xPos, yPos + STEP_SIZE, zPos)
                elif selection == "Y -":
                    goto(xPos, yPos - STEP_SIZE, zPos)

                elif selection == "Z +":
                    goto(xPos, yPos, zPos + STEP_SIZE)
                elif selection == "Z -":
                    goto(xPos, yPos, zPos - STEP_SIZE)
                    


        if mode == "Print":
            files = os.listdir("gcode")
            selection = menu(files)

            if selection != "back":
                return selection
scroll = 0
cursorPos = 0
savedDataSet = []

def menu(options, save = True):
    global scroll, cursorPos, savedDataSet
    #path = "C:\\Users\\caleb\\OneDrive\\Desktop\\3D_PRINT3R"
    #files = os.listdir(path)
    files = options
    #files2 = glob.glob(path)
    #print(files2)

    #128px tall
    #Set the selected index
    firstTime = savedDataSet != options 

    if not save or firstTime:
        scroll = 0
        cursorPos = 0
    savedDataSet = options

    NUM_DISPLAYED = 6
    GAP = 0
    TOP_GAP = 5
    HEIGHT = 20 #ev3.screen.height/NUM_DISPLAYED
    WIDTH = ev3.screen.width

    #Variable to store if the buttons have been released 
    upReleased = True
    downReleased = True

    centerReleasedEver = False
    backReleasedEver = False

    
    
    update = True
    while True:
        if update:
            ev3.screen.clear()
            update = False

            displayedFiles = files[scroll:scroll+NUM_DISPLAYED]
            
            for index, name in enumerate(displayedFiles):
                y = index*(HEIGHT + GAP) + TOP_GAP
                
                
                #ev3.screen.draw_text(GAP, y, name, text_color=Color.BLACK)
                selected = index == cursorPos

                
                if selected:
                    #Clear
                    ev3.screen.draw_box(GAP, y, GAP + WIDTH, y + HEIGHT, r=0, fill=True, color=Color.BLACK)
                    #Text
                    ev3.screen.draw_text(GAP, y, name, text_color=Color.WHITE)
                else:
                    #Clear
                    ev3.screen.draw_box(GAP, y, GAP + WIDTH, y + HEIGHT, r=0, fill=True, color=Color.WHITE)
                    #Text
                    ev3.screen.draw_text(GAP, y, name, text_color=Color.BLACK)

                

        if pressed(Button.DOWN) and downReleased:
            downReleased = False
            #If the cursor isn't at the bottom
            if cursorPos < len(displayedFiles) -1:
                cursorPos += 1
                update = True
            else: #If it is
                #Scroll the screen down
                if scroll < len(files) - NUM_DISPLAYED:
                    update = True
                    scroll += 1


        if pressed(Button.UP) and upReleased:
            upReleased = False
            #If the cursor isn't at the top
            if cursorPos > 0:
                cursorPos -= 1
                update = True
            else: #If it is
                if scroll > 0:
                    update = True
                    scroll -= 1

        #Release resets
        if not pressed(Button.DOWN):
            downReleased = True

        if not pressed(Button.UP):
            upReleased = True

        
        if not pressed(Button.CENTER):
            centerReleasedEver = True

        if not pressed(Button.LEFT):
            backReleasedEver = True

        #Enter
        if pressed(Button.CENTER) and centerReleasedEver:
            selectedName = files[scroll + cursorPos]
            return selectedName

        #Back
        if pressed(Button.LEFT) and backReleasedEver:
            return "back"


def pressed(button):
    return button in ev3.buttons.pressed()


prevF = 1000
prevX = 0
prevY = 0
prevZ = 0


# Write your program here.

#Reset the motors
reset()


#Run file selection and get output
fileName = UI()

ev3.screen.clear()


ev3.speaker.beep()





"""
for i in range(5):
    extruderTo(RETRACT)
    time.sleep(2)
    extruderTo(OFF)
    time.sleep(2)
    extruderTo(EXTRUDE)
    time.sleep(2)
"""

movementMode = "Absolute"

if not degreePerMMTest:
    goto(0, 0, Z_SIZE)

    #extruderTo(OFF)
    #extruderOff()
    print("Heating extruder...")
    ev3.speaker.beep()
    #time.sleep(90)





    #Get gcode
    print("Opening G-Code file...")
    ev3.speaker.beep()


    try:
        gcode = open( "gcode/"+ fileName)
        tasks = gcode.readlines()
    except OSError:
        print("File not found")
        message("File not found")
        tasks = []



    print("File loaded!")
    ev3.speaker.beep()

    process("G0",0,0,0.95,e=False)
    process("G1",0,Y_SIZE-10,0.95, e=True)


    #Percentage
    percent = 0
    maxLines = len(tasks)

    layerHeight = float(tasks[3][14:])
    minZ = float(tasks[6][6:])
    maxZ = float(tasks[9][6:])

    layers = int(((maxZ - minZ) /layerHeight) +1)
    print("DAta")
    print(layerHeight)
    print(minZ)
    print(maxZ)
    print(layers)
    print("DONE")


    print("Starting to print.")

    #First line correction
    first = True

    index = -1
    layer = 0
    for line, task in enumerate(tasks):
        

        if task[0:7] == ";LAYER:":
            layer = int(task[7:].strip()) + 1
            print("layer: " + str(layer))

        if pressed(Button.CENTER):
            print("canceling build...")
            message("canceling build...")
            break

        if True:
            print(line+1)
        #try:
            #Draw percentage
            #percent = round((index/maxLines)*100)
            percent = round(((layer-1)/layers)*100)
            ev3.screen.clear()
            ev3.screen.draw_box(50, 30, 150, 50, r=0, fill=False, color=Color.BLACK)
            ev3.screen.draw_box(50, 30, 50 + (100*(percent/100)), 50, r=0, fill=True, color=Color.BLACK)
            ev3.screen.draw_text(70, 60, str(percent) + "%", text_color=Color.BLACK)
            ev3.screen.draw_text(70, 80, "layer "+str(layer) , text_color=Color.BLACK)
            print(str(percent) + "%")

            #Break (Hold down LEFT to cancel build)
            if Button.LEFT in ev3.buttons.pressed():
                print("Canceling build...")
                #goto(30, 50, 20)
                break

            if task[0:4] == "EXIT" or line == len(tasks) - 25:
                print("breaking at " + task)
                break

            if task[0] != ";" and task[0] == "G":
                



                index += 1
                #Remove newline characters
                task = task.strip()
                
                #Split into individual parts
                task = task.split()

            
                

                #Get rid of the letters at the begenning of the items (except for the "G" type )
                #for i in range(1,len(task)):
                #    task[i] = task[i][1:]


                g = task[0]
                f = prevF
                x = prevX
                y = prevY
                z = prevZ
                e = False
                

                print(task)
                for i in task:
                    if i[0] == "F":
                        f = float(i[1:])
                    elif i[0] == "X":
                        x = float(i[1:])
                    elif i[0] == "Y":
                        y = float(i[1:])
                    elif i[0] == "Z":
                        print(i[1:])
                        print(float(i[1:]))
                        z = float(i[1:])
                    elif i[0] == "E":
                        e = True
                    elif i[0] == "G":
                        pass
                    elif i[0] == ";":
                        #Comment
                        break
                    else:
                        print("ERROR. WRONG STARTING CHAR IN GCODE")
                        
                #if first:
                #    first = False
                #    process("G0",x,y,z,f,e)
                
                print(g)
                if g == "G1" or g == "G0":
                    process(g, x, y, z, f, e)
                elif g == "G90":
                    movementMode = "Absolute"
                elif g == "G91":
                    movementMode = "Relative"
        #except Exception as e:
        #    print("On line " + str(line + 1) + ":\n")
        #    raise Exception(e)

    extruderTo(OFF)
    goto(0, Y_SIZE, Z_SIZE)
    print("Print ended")

