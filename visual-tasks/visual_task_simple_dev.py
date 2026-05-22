from psychopy import core, visual, event, parallel
import matplotlib.pyplot as plt
import serial # install pyserial library to use serial
import numpy as np

import pandas as pd
# from byte_triggers import ParallelPortTrigger
from stimuli.trigger import ParallelPortTrigger



## PARAMETERS

def logTime(clock,t,idx):
    t[idx] = clock.getTime()
    print(f'idx: {idx}')

def experiment():

    N = 50 # number of trials
    triggerValue = [1,2] # stim trigger value
    images = ['checkerboard_1.png','checkerboard_2.png']
    triggerPort = {'LPT': 0xEFE8,
                   'arduino': 'COM3'}
    
    triggerImp = 'ms'
    # triggerImp = 'gb'
    
    ISI = 0.2 # interstimulus interval in seconds

    instructions = 'Please fix the center of the screen. Press any key to start.'
    fixation = '+'

    ## INIT
    # init events
    event.globalKeys.clear()

    # init trigger
    if triggerImp == 'ms':
        trigger = ParallelPortTrigger(triggerPort['arduino'], delay=100)
    
    if triggerImp == 'gb':
        trigger = Trigger(source='arduino', port=triggerPort['arduino'])
    
    # init main window
    win = visual.Window(size=(1920,1080),fullscr=True,winType='pyglet',waitBlanking=True,screen=0, color=[-1,-1,-1])

    # init screen
    textStim = visual.TextStim(win,instructions)

    textStim.draw()

    imgStim = []

    for img in images:
        imgStim.append(visual.ImageStim(win,img))
        
    for img in imgStim:
        img.autoDraw = False

    ## EXPERIMENT
    win.flip()
    event.waitKeys()
    textStim.text = fixation
    textStim.draw()
    win.flip()
    
    if triggerImp == 'gb':
        trigger.setData(0)
    core.wait(0.5)
    
    # init logs
    t_callOnFlip = np.zeros(N)
    t_flip = np.zeros(N)
    t_beforeFlip = np.zeros(N)
    t_afterFlip = np.zeros(N)
    t_afterTrigger = np.zeros(N)
    
    # psychopy internal clock
    myClock = core.monotonicClock
    
    for n in range(N):
        print('trial '+str(n+1)+'/'+str(N))
        imgStim[n%2].draw()
        
        # if triggerImp == 'ms':
        #     win.callOnFlip(trigger.signal,triggerValue[n%2])
        if triggerImp == 'gb':
            win.callOnFlip(trigger.setData,triggerValue[n%2])
        win.callOnFlip(logTime,myClock,t_callOnFlip,n)
        t_beforeFlip[n] = myClock.getTime()
        t_flip[n] = win.flip(clearBuffer=True)
        t_afterFlip[n] = myClock.getTime()
        
        if triggerImp == 'ms':
            trigger.signal(triggerValue[n%2])
        
        if triggerImp == 'gb':
            core.wait(0.01)
            trigger.setData(0)
        t_afterTrigger[n] = myClock.getTime()
        
        # ISI is controlled by number of frames
        # while(myClock.getTime() - t_flip[n] < ISI):
        #     imgStim[n%2].draw()
        #     win.flip(clearBuffer=True)
        
        # ISI is controlled by a time in ms
        while(myClock.getTime() - t_flip[n] < ISI):
            pass


    textStim.text = 'The experiment is finished. Press any key to close.'
    textStim.draw()
    win.flip()
    event.waitKeys()
    win.close()
    if triggerImp == 'trigger':
        trigger.close()
    logs = pd.DataFrame({'t_callOnFlip': t_callOnFlip,
                         't_beforeFlip': t_beforeFlip,
                         't_flip': t_flip,
                         't_afterFlip': t_afterFlip,
                         't_afterTrigger': t_afterTrigger
                        })
    
    return logs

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



t_ms = experiment()

t = t_ms

plt.figure()
plt.plot((t['t_callOnFlip'] - t['t_flip'])*1000, marker='x',linestyle='None')
plt.title('Delay between flip and callOnFlip')
plt.xlabel("Trials")
plt.ylabel("Delay [ms]")


plt.figure()
plt.plot((t['t_afterFlip'] - t['t_flip'])*1000, marker='x',linestyle='None')
plt.title('Delay between flip and flip returns')
plt.xlabel("Trials")
plt.ylabel("Delay [ms]")


plt.figure()
plt.plot((t['t_beforeFlip'] - t['t_flip'])*1000, marker='x',linestyle='None')
plt.title('Delay between flip and flip command')
plt.xlabel("Trials")
plt.ylabel("Delay [ms]")

plt.figure()
plt.plot((t['t_afterTrigger'] - t['t_flip'])*1000, marker='x',linestyle='None')
plt.title('Delay between flip and after trigger')
plt.xlabel("Trials")
plt.ylabel("Delay [ms]")
