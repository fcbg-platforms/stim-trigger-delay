from psychopy import core, visual
from byte_triggers import ParallelPortTrigger


trigger = ParallelPortTrigger("COM3")
win = visual.Window(size=(1920,1080), waitBlanking=True, screen=0)
textBox = visual.TextStim(win,'experiment is about to begin')

text = []
text.append('This is my first condition')
text.append('This is my second condition')

N_trials = 10
ISI = .5

# trigger.signal(0)
textBox.draw()
win.flip()
core.wait(3)

for n in range(N_trials):
    textBox.text = text[n%2]
    textBox.draw()
    
    # trigger.signal will be called when the buffer flip is done
    win.callOnFlip(trigger.signal, n%2+1)
    t_flip = win.flip()
    
    # call flip in a loop so that the real ISI is a multiple of the frame refresh period
    while (core.monotonicClock.getTime() - t_flip) < ISI:
        textBox.draw()
        win.flip()
        
textBox.text = 'experiment finished'
textBox.draw()
win.flip()
core.wait(3)
win.close()