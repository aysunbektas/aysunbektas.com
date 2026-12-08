import numpy as np, soundfile as sf, sys
from nara_wpe.wpe import wpe
from nara_wpe.utils import stft, istft
x, sr = sf.read('raw7187.wav')
taps, delay = int(sys.argv[1]), int(sys.argv[2])
size, shift = 1024, 256
Y = stft(x[None], size=size, shift=shift).transpose(2, 0, 1)
Z = wpe(Y, taps=taps, delay=delay, iterations=3, statistics_mode='full').transpose(1, 2, 0)
z = istft(Z, size=size, shift=shift)[0, :len(x)]
sf.write(sys.argv[3], z, sr, subtype='FLOAT')
