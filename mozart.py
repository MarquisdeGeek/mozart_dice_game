import copy
import random
import music21
from renderer import Renderer

class Mozart:

    def __init__(self, cfg):
        self.cfg = cfg
        
        self.all_score = music21.converter.parse(cfg.midi_filename, quantizePost=False)
        self.all_score = self.all_score.flatten()

        # Assume the repeat is in the middle
        self.repeat_bar = int(len(self.cfg.table[0])/2 -1)
        self.repeat_column = [row[7] for row in self.cfg.table]
        
        # Bars like 30, 81, 24, 100, 107, 91, 127, 94, 123, 33, and 5 are the repeats
        # So any bars after 5 must be incremented by 1. Any after 5 & 24 by 2, etc
        # Therefore, count how many 'extra repeat bars' there are when trying to index each
        # measure, and store the absolute bar in a separate array.
        total_measures = len(self.cfg.table) * len(self.cfg.table[0])
        self.midi_measure = [ measure+sum(x < measure for x in self.repeat_column)-1 for measure in range(1,total_measures+1) ]
        
        time_sig = self.all_score.recurse().getElementsByClass(music21.meter.TimeSignature).first()
        self.measure_time_length = time_sig.numerator * (4 / time_sig.denominator)


    def dice_roll(self):
        return sum([random.randint(1, self.cfg.dice_sides) for _ in range(self.cfg.dice_count)])


    def dice_setname(self):
        return f"{self.cfg.dice_count}d{self.cfg.dice_sides}"


    def sequence_at(self, row, column):
        return self.cfg.table[row][column]


    def generate(self, composition):
        combined = music21.stream.Stream()
        combined.insert(0, music21.tempo.MetronomeMark(number=80)) # TODO: something better
        
        # THe composition bars are between 1 and 176 (e.g.)
        # Note that we repeat the first section, with a variation.
        # The first repeat, in column 8, uses midi_measure[bar-1]
        # The second is midi_measure[bar-1]+1
        # 1. Start
        full_composition_measures = [self.midi_measure[bar - 1] for bar in composition[:self.repeat_bar+1]]

        # 2. The repeat
        full_composition_measures.extend(full_composition_measures)
        # (with the second version
        full_composition_measures[len(full_composition_measures) - 1] += 1

        # 3. End
        full_composition_measures.extend([self.midi_measure[bar - 1] for bar in composition[self.repeat_bar+1:]])

        # Now build it!
        for bar in full_composition_measures:
            bar_stream = self._extract_bar(bar)
            combined.append(bar_stream)

        # Unfortunately, MIDI files might have short notes that XML can't
        # handle. So prune these on a clone of the original, so playbacks still
        # gets the flourishes.
        # This flatten process also destroys any parts/voicings that would let us
        # see a bass clef. It's a thing for the future.
        min_duration = 1/4
        pruned = copy.deepcopy(combined).flatten()

        self._filter_short_notes(pruned, min_duration)
              
        image = Renderer.create_image(pruned)

        return (combined, image)


    def _fix_duration(self, n):
        expressible_durations = [4.0, 2.0, 1.5, 1.0, 0.75, 0.5, 0.25, 0.125, 0.0625]  # e.g. whole to 64th notes
        n.quarterLength = min(expressible_durations, key=lambda d: abs(d - n.quarterLength))


    def _filter_short_notes(self, stream, min_duration):
        for n in stream.recurse().notesAndRests:
            self._fix_duration(n)
            if n.quarterLength < min_duration:
                n.activeSite.remove(n)
        

    def _round_duration(self, n, step):
        n.quarterLength = round(n.quarterLength / step) * step


    def _extract_bar(self, bar):
        bar_length = self.measure_time_length
        start_time = bar * bar_length
        end_time = start_time + bar_length

        s = music21.stream.Stream()
        
        for el in self.all_score:
            if (el.offset >= start_time and el.offset < end_time):
                new_el = copy.deepcopy(el)
                s.insert(el.offset - start_time, new_el)
             
        return s
