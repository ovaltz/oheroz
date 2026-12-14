import sys, pickle, warnings, logging
logging.disable(logging.WARNING); warnings.filterwarnings('ignore')
from basic_pitch.inference import predict
from basic_pitch import ICASSP_2022_MODEL_PATH
for n in sys.argv[1:]:
    _, midi, notes = predict('ref/trilha_%s.mp3' % n, ICASSP_2022_MODEL_PATH, onset_threshold=0.5, frame_threshold=0.3, minimum_note_length=80)
    midi.write('transc/%s.mid' % n)
    notes = [(float(s), float(e), int(p), float(a)) for s, e, p, a, *_ in notes]
    pickle.dump(notes, open('transc/%s.pkl' % n, 'wb'))
    print(n, len(notes), 'notas', 'faixa', min(x[2] for x in notes), max(x[2] for x in notes))
