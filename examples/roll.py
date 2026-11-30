from mmm_terroir import *
from mmm_terroir.helpers.BufferHelper import BufferHelper
import random as rand

roll = Roll()

roll.set_events(
    [
        [
            rand.uniform(0, 50),
            [
                [rand.randint(60 - 12, 72 + 12)],
                [rand.uniform(0.125, 1.0)],
                [rand.uniform(0.125, 0.5)],
                [{}],
            ],
        ]
        for i in range(600)
    ]
)
roll.quantize()
roll.play()

roll.show()

bufs = [
    "user/works/DalNiente-ChimeraEtudes/Sound-Files/snarling-snake.wav",
    "user/works/DalNiente-ChimeraEtudes/Sound-Files/bleating-goats.wav",
    "user/works/DalNiente-ChimeraEtudes/Sound-Files/lion-lament.wav",
]


out = BufferHelper.analyze_buffers(
    [bufs[2]],
    ["yin", "rms", "onsets"],
    "tmp/test_analysis.json",
    onset_settings={"metric": "spectral_flux", "threshold": 0.05, "min_slice_len": 0.5},
)

yins = BufferHelper.load_analyses("tmp/test_analysis.json")

out["lion-lament.wav"]["onsets"] = []
times = [0, 3.24, 6.86, 10.45, 13.38, 16.81, 19.63, 21.53, 24.66]
for i in times:
    out["lion-lament.wav"]["onsets"].append(i * 44100)

BufferHelper.save_analysis(out, "tmp/test_analysis_reformatted.json")

BufferHelper.plot_analyses(
    ["waveform", "yin", "onsets"],
    out,
    {"yin": {"min_confidence": 0.95, "as_midicents": False}},
)

BufferHelper._plot_waveform(bufs[0], None)


from mmm_python.Helpers import SpeakerHelper
from math import pi

SpeakerHelper.show_2d_array(SpeakerHelper.generate_circular_array(12, 0, as_pairs=True))

SpeakerHelper.show_3d_array(
    SpeakerHelper.generate_spherical_array([6, 4, 8], [0, 3 / pi, -3 / pi])
)


SpeakerHelper.generate_circular_array(8, 0.0, as_pairs=True)
