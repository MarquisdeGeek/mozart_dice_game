from guizero import App, Picture
from interface import Interface
from config import Config
from mozart import Mozart

app = App(title="Mozart's Music Dice", width=1024, height=1000)

pic = Picture(app, image="res/title.png")

cfg = Config('cfg/MozartRulesMinuet.txt')

# TODO: Handle the trios, perhaps from the original MIDI files?!?!
# cfg = Config('cfg/MozartRulesTrio.txt')
mozart = Mozart(cfg)
iface = Interface(app, mozart)


app.display()