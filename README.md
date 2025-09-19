# Mozart Dice Game

A pseudo-desktop app to generate random minuets according the rules of the infamous game. A trial project to experiment with music21 and guizero.

# Install

Just do:

```
pip3 install -r requirements.txt
```

# Running

```
python3 main.py
```

Operation is to:
1. Select a pattern for each measure of the music by clicking on the number(s). A simple way to populate the grid is by clicking "Roll 2d6"
2. Click on "Generate MIDI" to combine all the sections. A visual should appear at the bottom of the window
3. Either playback this tune (with the far right ">" button) or Save to file for further manipulation

Note that the filename is determined by the time of the last time you clicked "Generate MIDI".



# Credits

https://www.aswinvanwoudenberg.com/posts/musikalisches-wuerfelspiel/

For the source MIDI, since I didn't want to use (and manipulate) the ones I had originally used in my MDG project from 1998.

