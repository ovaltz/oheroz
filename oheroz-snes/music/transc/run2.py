import sys, pickle, warnings, logging, librosa, soundfile as sf
logging.disable(logging.WARNING); warnings.filterwarnings('ignore')
from basic_pitch.inference import predict
from basic_pitch import ICASSP_2022_MODEL_PATH
for n in sys.argv[1:]:
    y, sr = librosa.load('ref/trilha_%s.mp3' % n, sr=22050)
    H, P = librosa.effects.hpss(y, margin=2.0)
    sf.write('transc/%s_h.wav' % n, H, sr)
    _, midi, notes = predict('transc/%s_h.wav' % n, ICASSP_2022_MODEL_PATH, onset_threshold=0.4, frame_threshold=0.25, minimum_note_length=70)
    notes = [(float(s), float(e), int(p), float(a)) for s, e, p, a, *_ in notes]
    pickle.dump(notes, open('transc/%s.pkl' % n, 'wb'))
    midi.write('transc/%s.mid' % n)
    print(n, len(notes))
