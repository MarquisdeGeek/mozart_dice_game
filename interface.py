import time
from guizero import Text, Box, PushButton, Box
from renderer import Renderer
from playback import Playback

class Interface:
    bgColorSelect = 'lightblue'
    bgColorSelectOff = 'lightgrey'
    col_width = 3 # grid cell width, in characters
    col_ui_main = 28
    
    def __init__(self, app, mozart):
        self.app = app
        self.mozart = mozart
        self.rows = mozart.cfg.distincts
        self.measures = mozart.cfg.bars
        self.score_render = None

        titlebox = Box(app, layout="grid")

        # A few basic interface controls
        PushButton(titlebox, text=f"Roll {mozart.dice_setname()}", grid=[0,0], width=self.col_ui_main, command=lambda: [self.randomizeGrid(), self.ui_refresh() ])
        self.btn_generate = PushButton(titlebox, text=f"Generate MIDI", grid=[1,0], width=self.col_ui_main, enabled=False, command=self.generate_MIDI)
        self.btn_results = PushButton(titlebox, text=f"...", grid=[2,0], width=self.col_ui_main, enabled=False, command=self.save_MIDI)
        self.btn_playback = PushButton(titlebox, text="", width=1, grid=[3,0], enabled=False, command=self.play_or_stop)

        # The main grid for all MIDI options
        grid_box = Box(app, layout="grid")

        for col in range(self.measures):
            Text(grid_box, text=f"m{col + 1}", grid=[col+1, 0], width=self.col_width)

        self.buttons = {}
        for row in range(self.rows+1):
            if row == 0: # ignore the top row
                continue
            
            # Add a dice roll result
            Text(grid_box, text=f"{mozart.cfg.dice_count + row - 1}", grid=[0, row], width=self.col_width)

            # Add a row of buttons, one per bar/measure
            for col in range(self.measures):
                # Create a button and place it at (row, col)
                btn = PushButton(grid_box, text=f"{mozart.sequence_at(row-1, col)}", grid=[col+1, row], width=self.col_width)
                btn.args = (row-1,col)
                btn.update_command(lambda b=btn: [ self.select_in_column(b.args[0], b.args[1]), self.ui_refresh() ])
                self.buttons[(btn.args)] = btn

        # Select nothing in all buttons, to ensure bgcolor/styling is applied
        for col in range(self.measures):
            self.select_in_column(-1, col)
        
        # Not strictly necessary, because we disable button above, but it's polite
        self.ui_refresh()

        # Primarily to change the button text when the music stops
        app.repeat(500, self.ui_refresh)


    def select_in_column(self, row, col):
         for r in range(self.rows):
            self.buttons[(r, col)].bg = Interface.bgColorSelect if r == row else Interface.bgColorSelectOff


    def randomizeGrid(self):
         for col in range(self.measures):
            row = self.mozart.dice_roll()
            row -= self.mozart.cfg.dice_count # offset to first possible value
            self.select_in_column(row, col)


    def is_complete(self):
        composition = self.get_composition()
        return not any(x == 0 for x in composition)


    def is_generated(self):
        return self.score_render != None


    def get_composition(self):
        composition = []
        for col in range(self.measures):
            selection = self.get_selected(col)
            composition.append(selection)

        return composition


    def get_selected(self, in_column):
        for r in range(self.rows):
            if self.buttons[(r, in_column)].bg == Interface.bgColorSelect:
                return self.mozart.sequence_at(r, in_column)
                
        return 0


    def ui_refresh(self):
        if self.is_complete():
            self.btn_generate.enable()
        else:
            self.btn_generate.disable()

        if self.is_generated():
            self.btn_results.enable()
            self.btn_playback.enable()
            self.btn_results.text = f"Save to {self.score_filepath}"
        else:
            self.btn_results.disable()
            self.btn_playback.disable()

        if Playback.is_playing():
            self.btn_playback.text="■"
        else:
            self.btn_playback.text="▶"


    def generate_MIDI(self):
        composition = self.get_composition()
        results = self.mozart.generate(composition)

        if self.score_render != None:
            self.score_render.destroy() 

        self.score_stream = results[0]
        self.score_filepath = f"mozart_{int(time.time())}.mid"
        self.score_render = Renderer.add_label(self.app, results[1])

        self.ui_refresh()


    def save_MIDI(self):
        self.score_stream.write('midi', fp=self.score_filepath)


    def play_or_stop(self):
        if not Playback.is_playing():
            Playback.start(self.score_stream)           
        else:
            Playback.stop()

        self.ui_refresh()
            
