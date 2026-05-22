from psychopy import locale_setup
from psychopy import prefs
prefs.hardware['audioLib'] = ['ptb']
prefs.hardware['audioLatencyMode'] = 3

from psychopy import core, visual, sound, event, parallel
import matplotlib.pyplot as plt
import serial # install pyserial library to use serial
import numpy as np
import psychtoolbox as ptb
import pandas as pd


## PARAMETERS

def experiment():

    triggerSource = 'LPT'
    N = 2000 # number of trials
    triggerValue = [1,2] # stim trigger value
    images = ['checkerboard_1.png','checkerboard_2.png']
    triggerPort = 0xEFE8 # serial port arduino is connected to or LPT part address
    ISI = 0.15 # interstimulus interval in seconds
    triggerDuration = 0.01

    instructions = 'Please fix the center of the screen. Press any key to start.'
    fixation = '+'

    ## INIT
    # connect to Arduino for triggers
    trigger = Trigger(source=triggerSource, port=triggerPort)

    # init events
    event.globalKeys.clear()

    # init log pandas dataframe
    logs = pd.DataFrame(columns=['ts start trial','triggerValue'])

    win = visual.Window(size=(1920,1080),fullscr=True,winType='pyglet',waitBlanking=True,screen=1, color=[-1,-1,-1])

    # init screen
    textStim = visual.TextStim(win,instructions)

    textStim.draw()

    imgStim = []

    for img in images:
        imgStim.append(visual.ImageStim(win,img))


    # textStim.autoDraw = False


    ## EXPERIMENT
    win.flip()
    event.waitKeys()
    # core.wait(0.2)
    textStim.text = fixation
    textStim.draw()
    win.flip()
    core.wait(1.0)


    myClock = core.MonotonicClock()
    for n in range(N):
        t0 = myClock.getTime()
        print('trial '+str(n+1)+'/'+str(N))
        imgStim[n%2].draw()
        win.callOnFlip(trigger.setData,triggerValue[n%2])
        t_flip = win.flip()
        core.wait(triggerDuration)
        trigger.setData(0)
        
        # ISI is controlled by number of frames
        # for _ in range(9):
        #     imgStim[n%2].draw()
        #     win.flip()

        # ISI is controlled by a time in ms
        while(myClock.getTime() - t_flip < ISI):
            pass

        logs.loc[n,'trial duration'] = myClock.getTime() - t0
        # hprint(myClock.getTime() - t0)

    trigger.close()             # close port

    textStim.text = 'The experiment is finished. Thank you for your participation. Press any key to close.'
    textStim.draw()
    win.flip()
    event.waitKeys()
    win.close()

class Trigger:
    def __init__(self, source=None, port='LPT1', duration=0.01):
        self._source = source
        self._port = port
        self._duration = duration

        if source == 'arduino':
            self._device = serial.Serial(self._port,baudrate=115200)
            print(self._device.name)         # check which port was really used
            self._device.write((0).to_bytes(1,byteorder='big'))
        elif source == 'LPT':
            parallel.setPortAddress(port)
            parallel.setData(0)

        core.wait(0.1)

    def setData(self,value):
        if self._source is None:
            pass
        elif self._source == 'LPT':
            parallel.setData(value)
            # core.wait(self._duration,0.01)
            # parallel.setData(0)
        elif self._source == 'arduino':
            self._device.write(value.to_bytes(1,byteorder='big'))
            # core.wait(self._duration,0.01)
            # self._device.write((0).to_bytes(1,byteorder='big'))

        #print(clock.getTime())





    def close(self):
        if self._source is None:
            pass
        elif self._source == 'LPT':
            pass
        elif self._source == 'arduino':
            self._device.close()



experiment()
