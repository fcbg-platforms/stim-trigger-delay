import mne
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np


data_file = Path('./data/test_subject_2026-05-18_17-53-35.vhdr')

raw = mne.io.read_raw_brainvision(data_file, preload = True)

fs = raw.info['sfreq']

raw.drop_channels('BIP2')

raw.rename_channels({'BIP1': 'Photodiode'})

events, event_id = mne.events_from_annotations(
    raw,
    regexp='Stimulus.*'
)

events = events[2:]

data = raw['Photodiode'][0].squeeze()
data = mne.filter.filter_data(data, l_freq = None, h_freq = 200, sfreq = fs)


ts = raw['Photodiode'][1].squeeze()

threshold = 0

delay = np.zeros(int(len(events)/2))

i = 0

plt.figure()
plt.plot(ts,data)

for evt in events:
    if evt[2] == 10001:
        idx = np.where(data[evt[0]:] > threshold)[0][0] + evt[0]
        
        delay[i] = np.where(data[evt[0]:] > threshold)[0][0]
        idx = evt[0] + delay[i]
        
        plt.axvline(evt[0]/fs, color='green', alpha=0.5)
        plt.axvline(idx/fs, color='red', alpha=0.5)
        i += 1

# Optional labels
plt.xlabel("Time [s]")
plt.ylabel("Voltage [V]")


plt.figure()
plt.plot(
    delay/fs*1000,
    marker='x',
    linestyle='None'
)
plt.title('Delay between trigger and photodiode response')
plt.xlabel("Trials")
plt.ylabel("Delay [ms]")

plt.show()

print(f'mean delay: {np.mean(delay)*1000/fs} ms')
print(f'std delay: {np.std(delay)*1000/fs} ms')




