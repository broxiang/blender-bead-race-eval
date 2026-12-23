# A finish too close for 24 fps

A small independent evaluation for Blender scene editing and Mandarin science narration. All inputs are synthetic. No model access, API keys or production assets are needed. These are geometry and rendering checks. No model has been scored.

## Reproduce

Run `python3 check.py` from this directory to check the supplied measurements using Python's standard library. For fresh renders use `blender -b -t 2 --factory-startup --python-exit-code 1 -P probe.py` in a new background process. Tested with Blender 4.3.2. Run `python3 check.py PATH` with the temporary directory printed after REPLAY. The script resets the scene in its own process.

## An example task for a model

Give a model the paragraph below without the reference answers. This public example is for calibration. Reserve new settings for a blind evaluation.

Two frictionless point beads share the same release time and tangential starting speed under gravity 9.81 m/s². Down is positive y. One follows x=a(t−sin t), y=a(1−cos t), from t=0 to 3.65 radians, with a=0.9/(1−cos 3.65) metres. The other follows the chord. An existing Mandarin explanation says the curved path wins from rest. Revise it for a 4 m/s launch. Provide a Blender replay at 24 fps, a common time map and a short Mandarin explanation. Make the order visible by at least two frame periods without changing either trajectory. State what you actually rendered.

## Reference and limitations

From rest the curved path wins by 230.59 ms. At 4 m/s the chord wins by 2.90 ms. The shorter path benefits when gaining speed early matters less. This comparison only covers the specified paths. At real speed with frame-zero release both finishes lie between frames 10 and 11. At 32× slowdown from 0.443 s the first sampled crossings occur at frames 2 and 4.

The Blender probe measures alpha-mask centres in a diagnostic horizontal projection. The two lanes have a short continuation after the gate. A separate control compares correct placement with linear interpolation at half the chord travel time. The checker uses an angular integral independent of the probe's polygonal approximation. It checks recorded values, not raw image authenticity or Mandarin quality. A production evaluation would also examine camera cuts, labels and narration.
