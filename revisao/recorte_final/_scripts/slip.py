import os, sys, pickle
GAME = r'C:\Users\Valter Kobayashi\Downloads\oHeroz\oheroz-claude-code\oheroz-snes'
tools = os.path.abspath(sys.argv[1]); OUT = os.path.abspath(sys.argv[2])
sys.path.insert(0, tools); os.chdir(GAME)
import build_snes as B; os.chdir(GAME)
import stage8 as F8
ep = B.build_energy()[0]
pickle.dump({'slipper': (ep, {'S': F8.slipper32(ep)}), 'mae_cut': F8.mae_cut(8)}, open(OUT, 'wb'))
