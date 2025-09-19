class Config:
    def __init__(self, filepath):
        with open(filepath, "r") as file:
            lines = file.read().splitlines()

        self.midi_filename = lines[0]
        self.midi_filepath = lines[1]
        self.bars = int(lines[2])

        dice = lines[3].split()
        self.dice_count = int(dice[0])
        self.dice_sides = int(dice[1])
        self.distincts = self.dice_count * (self.dice_sides - 1) + 1

        self.table = []

        for row in lines[4:]:
             self.table.append([ int(n) for n in row.split() ])

