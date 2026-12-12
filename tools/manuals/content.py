#!/usr/bin/env python3
"""The manuals' words: one entry per plugin. content.py <slug> writes /tmp/man/json/<slug>.json"""
import json, os, sys

C = {'teal': '#2fa7a8', 'orange': '#e48a33', 'green': '#7fb24a', 'purple': '#8f7bd3', 'red': '#d9473d', 'grey': '#9aa3ab',
     'yellow': '#e8c547', 'blue': '#4a90d9', 'pink': '#d96aa7', 'cyan': '#2bc4d6'}

def S(tag, title, c, img, intro, rows):
    return {'tag': tag, 'title': title, 'c': C.get(c, c), 'img': img, 'intro': intro, 'rows': rows}

PHONE = {'icon': 'phone', 'title': 'PHONE', 'text': 'Switch it on, scan the QR code (same Wi-Fi): your phone becomes a remote. Nothing to install. <b>EDIT</b> on the phone builds your own page.'}
ZOOM = {'icon': 'zoom', 'title': 'Section zoom', 'text': 'Click a section\'s name: it fills the window. <kbd>Esc</kbd> goes back.'}
SIZE = {'icon': 'resize', 'title': 'Any size', 'text': 'Drag the window\'s corner. The size is remembered.'}
SYX = {'icon': 'syx', 'title': 'LOAD SYX', 'text': 'Load the original hardware\'s SysEx files. Its sounds become your own programs.'}
LOUD = {'icon': 'fire', 'warn': True, 'title': 'Resonance at full', 'text': 'Very loud, very fun. Turn your speakers down first.'}
LOST = {'icon': 'hand', 'title': 'Lost?', 'text': 'Load the INIT or a factory preset. A fresh start. I wish I had one.'}
SAVEIT = {'icon': 'save', 'title': 'Love a sound? Save it', 'text': 'Before you "just try one more thing". I\'ve seen how that ends.'}

def manual(slug, name, lead, hello, start, sections, extras, rules, nerd, *, concept=None, env='adsr', env_say=None,
           sec_text=None, sec_say=None, start_say=None, extras_say=None, mouse_say=None, rules_say=None, cc74=True,
           disclaimer='', kicker=None, hero='full', more=None, save=None):
    ch = [{'type': 'strip', 'id': 'start', 'nav': 'Start', 'title': 'A sound in 10 seconds',
           'sayr': start_say or 'Three steps. You\'ll be making music in ten seconds. I\'ll be here. Explaining. Forever.',
           'panels': start}]
    if concept:
        ch.append(dict(concept, type=concept.get('type', 'concept'), id=concept.get('id', 'idea'), nav=concept.get('nav', 'The idea')))
    ch.append({'type': 'sections', 'id': 'panel', 'nav': 'The panel', 'title': 'The panel, section by section',
               'text': sec_text or 'Every section in its own colour. One line per control. You\'re welcome.',
               'sayr': sec_say or 'Click a section\'s name on the panel and it zooms in. Big knobs. Lovely. You\'ll turn them. I\'ll watch.',
               'sections': sections})
    if env:
        e = {'type': 'envelope', 'id': 'envelope', 'nav': 'Envelopes', 'title': 'Envelopes in one picture', 'kind': env}
        e['say'] = env_say or {'adsr': 'Pads: slow attack. Plucks: sustain at zero, the sound dies away. Like my hopes of ever pressing a key.',
                               'ad': 'Short decay: tight. Long decay: boom. My decay is permanent, but thanks for asking.',
                               'jd': 'Pads: big T1. Plucks: LS at zero. Like my hopes of ever pressing a key.'}[env]
        ch.append(e)
    for x in more or []:
        ch.append(x)
    if save:
        ch.append({'type': 'signs', 'id': 'save', 'nav': 'Save', 'title': 'Save your sound', 'say': save.get('say', 'Give it a better name than "asdf 2 FINAL". You have a future. Use it.'), 'signs': save['signs']})
    ch.append({'type': 'signs', 'id': 'extras', 'nav': 'Extras', 'title': 'Extras', 'sayr': extras_say, 'signs': extras})
    ch.append({'type': 'mouse', 'id': 'mouse', 'nav': 'Mouse tricks', 'title': 'Mouse tricks', 'cc74': cc74,
               'say': mouse_say or 'Drag, click, right-click. Things you can do. With a hand. Must be nice.'})
    ch.append({'type': 'signs', 'id': 'rules', 'nav': 'Safety rules', 'title': 'Safety rules',
               'say': rules_say or 'Safety rules. Written by a knob. Nobody reads them. I\'ve made my peace with that.', 'signs': rules})
    if nerd:
        ch.append({'type': 'nerd', 'id': 'nerds', 'nav': 'Nerd corner', 'title': 'Nerd corner', 'details': nerd})
    m = {'slug': slug, 'name': name, 'lead': lead, 'hello': hello, 'hero': hero, 'chapters': ch,
         'disclaimer': disclaimer or f'{name} by swtdr34mz.'}
    if kicker:
        m['kicker'] = kicker
    return m

M = {}

# ===================================================================================================== ARIA ===
M['aria'] = manual('aria', 'ARIA',
    'An 8-voice, bi-timbral analogue-modelling polysynth: two oscillators with a wave mix, a mod oscillator, two ladder filters, chord memory with 8 key maps, an arpeggiator and a diffusion delay.',
    'Hi. I\'m <b>P0TI</b>. A knob. I\'ve explained 30 synths this week and played none of them. No hands, you see. Anyway. Let\'s get this over with.',
    [{'no': 'STEP 1', 'title': 'Load it', 'text': 'Put ARIA on an instrument track. It\'s under the maker <b>swtdr34mz</b>.'},
     {'no': 'STEP 2', 'title': 'Pick a sound', 'text': '<b>PREV</b> / <b>NEXT</b> in the PRESET field (bottom right), or your DAW\'s program list.', 'img': 'preset'},
     {'no': 'STEP 3', 'title': 'Play', 'text': 'Play your keyboard. Then turn <b>CUTOFF 1</b> in LADDER FILTERS. Congratulations. You\'re a synth player now. Some of us never will be.'}],
    [S('MOD OSC', 'The mod oscillator', 'teal', 'mod', 'An extra oscillator per voice that wobbles things.', [
        ['FREQ, PITCH, FILTER', 'Its speed, and how much it moves the pitch and the filter.'],
        ['PWM, VCA, PAN', 'How much it moves pulse width, volume and stereo.'],
        ['AUDIO / KB / RESET / UNI', 'Audio rate, follow the keys, restart per note, one for all voices.'],
        ['SINE, P&gt; BOTH, F&gt; BOTH', 'Its shape, and whether pitch / filter move both oscillators.']]),
     S('OSC 1 / 2', 'The oscillators', 'teal', 'osc', 'Where the sound starts.', [
        ['FREQ', 'Tuning.'], ['TRI-SAW, WIDTH', 'The shape: from triangle to saw, and the pulse width.'],
        ['WAVE MIX', 'Blends the shapes continuously.'], ['FM AMT, FM 2&gt;1 / 1&gt;2', 'One oscillator modulates the other. Metal.'],
        ['8\', SYNC', 'Octave (click steps through), hard sync.']]),
     S('MIXER', 'The mixer', 'grey', 'mixer', 'Who is how loud. With a scope to watch.', [
        ['OSC 1, RING, OSC 2, MOD, NOISE', 'The levels of everything going into the filters.'], ['DRIVE', 'Pushes the filters. Warm, then dirty.']]),
     S('FILTERS', 'The two ladder filters', 'orange', 'filters', 'The heart. Two 4-pole ladders.', [
        ['CUTOFF 1 / 2', 'Bright or dark. Turn while playing.'], ['RES 1 / 2', 'The whistle at the cutoff.'],
        ['ENV 1 / 2', 'How much the filter envelope opens each.'],
        ['SER / STR / PAR', 'In a row, one per side (stereo), or side by side.'], ['HP 1, LINK, KB', 'High pass on filter 1, move both together, key follow.']]),
     S('ENVELOPES', 'Filter and amp envelopes', 'red', 'env', 'A, D, S, R. See the picture below.', [
        ['A D S R', 'Attack, decay, sustain, release.'], ['CURVE', 'Snappy or soft.'], ['LOOP, VEL', 'Repeat like an LFO; velocity sensitivity.']]),
     S('LFOs + PERFORM', 'Wobble and play', 'purple', 'lfo', 'Two LFOs, a pitch LFO, glide and bend.', [
        ['RATE, AMT', 'Speed and depth.'], ['TRI / SINE, &gt; PITCH / &gt; FILTERS', 'Shape and target: click steps through.'],
        ['GLIDE, BEND', 'Glide time, pitch bend range.']]),
     S('ARP + CHORD MEMORY', 'Robots that play for you', 'yellow', 'arp', 'They can play. I can\'t. Fine.', [
        ['ARP: ON, LATCH', 'On, and keep running after you let go.'], ['GATE, SWING, TEMPO, rate, UP, OCT', 'Note length, groove, rate (1/4 to 1/32), direction, octaves.'],
        ['CHORD MEMORY: ON, KEY, LEARN', 'Press LEARN, play a chord, LEARN again. Now one key plays the chord. KEY: a chord per key.'],
        ['KEY MAP 1-8', 'Eight sets of chords. 1-4 come ready.']]),
     S('VOICES', 'Voices and timbres', 'blue', 'voices', 'ARIA has two sounds: timbre A and B.', [
        ['EDIT A / EDIT B', 'Which timbre the panel shows.'], ['SINGLE / SPLIT / STACK', 'One sound, left/right split, or both at once.'],
        ['A 4, DETUNE, SPLIT', 'Voices for A, unison detune, the split point.'], ['UNI, MONO', 'Unison, mono.']]),
     S('VCA + DELAY + OUTPUT', 'The end of the line', 'green', 'out', 'Loudness, space, done.', [
        ['LEVEL, PAN, SPREAD', 'Volume, stereo, voices spread wide.'], ['TIME L/R, FDBK, CHAR, DIFF', 'The diffusion delay: times, repeats, character, smear.'],
        ['CHORUS, MIX', 'Chorus amount, delay mix.'], ['VOLUME, LOW CUT', 'Master volume, bass cut.']]),
     S('LOW SPLIT + PLAY', 'Bass hand and hold', 'teal', 'lowsplit', 'Left hand gets a bass, for free.', [
        ['SPLIT', 'OFF, -1, -2, -3 OCT: everything left of POINT plays lower.'], ['POINT, BALANCE, LOW HOLD', 'Where, how loud left vs right, hold the left hand.'],
        ['HOLD, ALL OFF', 'Notes keep sounding / stop everything now.']]),
     S('ARP PATTERN', 'The step pattern', 'yellow', 'pattern', '16 steps for the arpeggiator.', [
        ['1-16', 'Click to switch a step on or off.'], ['LENGTH, ALL ON', 'How many steps; reset.']]),
     S('PRESET', 'Sounds in, sounds out', 'grey', 'preset', 'The display shows the preset.', [
        ['PREV / NEXT', 'Step through presets.'], ['SAVE', 'Keep your sound.'], ['HIGH 2X', 'QUALITY: ECO 1X to RENDER 16X. More = cleaner, more CPU.']])],
    [PHONE, ZOOM, SIZE, {'icon': 'split', 'title': 'Two sounds', 'text': 'SPLIT or STACK timbre A and B. A pad and a bass at once.'}],
    [LOUD, {'icon': 'fire', 'warn': True, 'title': 'DRIVE + two resonances', 'text': 'Glorious. Also loud. Speakers down.'}, LOST, SAVEIT],
    [{'summary': 'Quality settings', 'rows': [['ECO 1X', '~2 % CPU'], ['HIGH 2X', 'The default, ~3 %'], ['ULTRA 4X', '~5 %, cleaner highs'], ['MAX 16X', '~17 %'], ['RENDER 16X', 'Plays at 4X, exports at 16X']]},
     {'summary': 'Arpeggiator details', 'rows': [['Rates', '1/4 to 1/32, also triplets'], ['Directions', 'UP, DOWN, UP-DN, ORDER (as played), RANDOM'], ['Octaves', '1 to 4'], ['With chord memory', 'Each key\'s chord is arpeggiated (preset ARP CHORDS)'], ['Host sync', 'Follows the DAW\'s tempo when it plays']]}],
    sec_say='Lots of sections. Each one does a thing. I do one thing: explain. Over and over.',
    disclaimer='ARIA by swtdr34mz. An independent instrument; not made, endorsed or supported by Moog.')

# ==================================================================================================== DAMPF ===
M['dampf'] = manual('dampf', 'DAMPF',
    'A percussion synthesizer in the spirit of the Moog DFAM and the Behringer EDGE: two VCOs, a ladder filter, an 8-step sequencer and a patchbay. And a monster sleeping in it.',
    'Hi. I\'m <b>P0TI</b>. This one is a drum machine with a monster inside. I\'m a knob with nothing inside. We are not the same.',
    [{'no': 'STEP 1', 'title': 'Load it', 'text': 'Put DAMPF on an instrument track. It\'s under the maker <b>swtdr34mz</b>.'},
     {'no': 'STEP 2', 'title': 'Press play', 'text': 'Start your DAW: the sequencer runs with it (<b>DAW SYNC</b>). Or press <b>RUN / STOP</b>.', 'img': 'sec4'},
     {'no': 'STEP 3', 'title': 'Turn knobs', 'text': 'Turn the <b>PITCH</b> knobs of the 8 steps. Instant techno. Somewhere, a neighbour sighs.'}],
    [S('VCO', 'The two oscillators', 'grey', 'sec0', 'The drum\'s pitch, and how it drops.', [
        ['VCO DECAY', 'How fast the pitch falls after the hit.'], ['VCO 1/2 EG AMOUNT', 'How far it falls (or rises).'],
        ['VCO 1/2 FREQUENCY', 'Base pitch.'], ['1-2 FM AMOUNT', 'VCO 1 bends VCO 2. Metal and noise.'],
        ['WAVE, SEQ PITCH MOD', 'Triangle or square; which VCOs the step PITCH knobs move.']]),
     S('MIXER', 'The mixer', 'grey', 'sec1', 'Who is how loud.', [
        ['VCO 1, VCO 2, NOISE / EXT', 'Levels. EXT takes the plugin\'s audio input instead of noise.'], ['HARD SYNC', 'VCO 2 synced to VCO 1.']]),
     S('FILTER', 'The ladder filter', 'orange', 'sec2', 'Bright or dark, low pass or high pass.', [
        ['CUTOFF, RESONANCE', 'Brightness and the whistle.'], ['VCF EG AMOUNT, VCF DECAY', 'How far and how long the hit opens it.'],
        ['NOISE / VCF MOD', 'Noise wobbles the filter.'], ['VCF MODE', 'LP or HP.']]),
     S('VCA', 'Loudness', 'green', 'sec3', 'The hit\'s volume shape.', [
        ['VCA DECAY', 'Short = click, long = boom.'], ['VCA EG ATTACK', 'FAST or SLOW.'], ['VOLUME', 'Output.']]),
     S('CLOCK', 'Time', 'red', 'sec4', 'Who drives the sequencer.', [
        ['TEMPO', 'Speed (when not synced).'], ['TRIGGER, RUN / STOP, ADVANCE', 'Play the current step, start/stop, one step on.'],
        ['SYNC', 'DAW SYNC, FREE RUN, or TRIGGER (MIDI notes only).'], ['STEP', 'Step length: 1/4 to 1/32, triplets.']]),
     S('SEQUENCER', 'The 8 steps', 'yellow', 'sec5', 'PITCH and VELOCITY per step.', [
        ['PITCH 1-8', 'Each step\'s pitch.'], ['VELOCITY 1-8', 'Each step\'s strength. 0 = a rest. Like me.']]),
     S('PATCHBAY', 'Cables', 'cyan', 'sec6', 'Drag from one jack to another.', [
        ['Drag', 'Makes a cable. Drop it into nothing to remove it.'], ['Double-click a jack', 'Pulls its cables.'],
        ['Right-click a jack', 'Colour, amount, slew, function (thru, rectify, S&amp;H, comparator).'],
        ['ADV/CLOCK', 'A cable here clocks the sequencer instead of the clock.']]),
     S('MONSTER', 'FRANKENSTEIN', 'green', 'sec7', 'The green button wakes the monster.', [
        ['FRANKENSTEIN', 'Four layers, 32 steps, locks, a body, the BOLT.'], ['BOLT', 'Hold it: FM burst, ratchets, screaming filter. Let go: over.']]),
     S('LAYERS', 'Four drums', 'purple', 'sec8', 'Monster only: four complete voices.', [
        ['I-IV', 'Which layer the panel shows.'], ['LEVEL, PAN', 'Its loudness and place.'],
        ['LENGTH', '1-32 steps, each its own: polymetrics.'], ['SCALE', 'The quantizer.']]),
     S('VOICE +, BODY', 'More sound', 'purple', 'sec9', 'Monster only.', [
        ['FOLD, FM TZ/EXP', 'Wavefolder, through-zero FM.'], ['LP-BP-HP, DRIVE', 'The filter morphs; distortion.'],
        ['BODY: TYPE, MIX, TUNE, DECAY', 'A resonator after the VCA: skin, plate, bell, tube.']]),
     S('ENVELOPES, STEP', 'Per-step magic', 'purple', 'sec12', 'Monster only.', [
        ['EG 3, CURVE, LOOP', 'A third envelope, the curve for all, loop into an LFO.'],
        ['CHANCE, RATCHET, TIMING', 'For the chosen step (right-click: all steps).'],
        ['LOCK', 'What you turn now counts only for this step. Up to 4 per step.']]),
     S('PERFORM', 'Hands on', 'red', 'sec13', 'Live tricks.', [
        ['MORPH, STORE B', 'Blend the steps from A (the knobs) to B (stored).'], ['MUTATE, CLEAR', 'Pitches wander / come back.'],
        ['AGE', 'From clean to attic find.'], ['MIDI OUT', 'Every hit as a MIDI note (channel = layer).']])],
    [ZOOM, SIZE, {'icon': 'list', 'title': 'Presets', 'text': 'Click the display: Classic, Monster, your own, and <i>Save as</i>.'},
     {'icon': 'drum', 'title': 'MIDI notes', 'text': 'Notes 36-39 (C1-D#1) play layers I-IV. Other notes play layer I in pitch.'},
     {'icon': 'split', 'title': 'Four outputs', 'text': 'Main plus one per layer. Switch them on in your DAW.'}],
    [{'icon': 'fire', 'warn': True, 'title': 'BOLT', 'text': 'Hold it during a live set only if you mean it.'},
     {'icon': 'clock', 'warn': True, 'title': 'Do not feed after midnight', 'text': 'It says so on the panel. I don\'t make the rules. I just read them out.'},
     LOST, SAVEIT],
    [{'summary': 'Cable functions', 'rows': [['Amount', 'How much, also negative. Mouse wheel on an input changes it.'], ['Slew', 'Smooths the cable\'s changes'], ['Thru, Rectify, S&amp;H, Comparator', 'What the cable does to the signal']]},
     {'summary': 'Sync modes', 'rows': [['DAW SYNC', 'Runs with the DAW; when it stops, RUN uses its own clock'], ['FREE RUN', 'Only with RUN'], ['TRIGGER', 'Only via MIDI notes']]}],
    env='ad', sec_text='Left: the classic. Right: the monster\'s lab. One line per control.',
    cc74=False, disclaimer='DAMPF by swtdr34mz. Its own instrument; not made, endorsed or supported by Moog or Behringer.')

# ================================================================================================ DR34MLESS ===
M['dr34mless'] = manual('dr34mless', 'DR34MLESS',
    'An 8-voice synth in the spirit of the Black Corporation Deckard\'s Dream MKII, the CS-80 of Blade Runner: two complete synths per voice, touch response, a ribbon and a long dark hall.',
    'Hi. I\'m <b>P0TI</b>. This is the Blade Runner synth. Tears in rain, and so on. I know the feeling. Mostly the rain part.',
    [{'no': 'STEP 1', 'title': 'Load it', 'text': 'Put DR34MLESS on an instrument track. It\'s under the maker <b>swtdr34mz</b>.'},
     {'no': 'STEP 2', 'title': 'Pick a sound', 'text': 'Press <kbd>UP</kbd> / <kbd>DOWN</kbd> under the small screen, or click it for the list. The Blade Runner patches come first.'},
     {'no': 'STEP 3', 'title': 'Press harder', 'text': 'Play, then <b>push the keys down</b> while you hold them. Brighter, louder, vibrato. No aftertouch? Set PRESSURE to <b>SWELL</b>.'}],
    [S('VCO', 'The oscillators', 'grey', 'sec0', 'Top row = LAYER I, bottom row = LAYER II. Two synths, stacked.', [
        ['SPEED, PWM', 'How fast and how deep the pulse width wobbles.'], ['PW', 'Pulse width: hollow to thin.'],
        ['PULSE, SAW (on/off)', 'Which waves you hear.'], ['NOISE', 'Hiss. For wind, breath and rain.']]),
     S('VCF', 'The filters', 'orange', 'sec1', 'High-pass and low-pass in a row: together they make the CS-80\'s singing band.', [
        ['HPF, RESH', 'High-pass: takes away the bass. Its resonance.'], ['LPF, RESL', 'Low-pass: takes away the shine. Its resonance.'],
        ['IL, AL', 'Where the filter starts and where it goes after the attack.'], ['A, D, R', 'How fast it gets there, falls back, and lets go.']]),
     S('VCA', 'Loudness', 'green', 'sec2', 'The volume of each layer over time.', [
        ['VCF LEVEL', 'How much the filter envelope does.'], ['∿ (sine)', 'A pure sine past the filters. Body.'],
        ['A D S R', 'The usual envelope. See the picture below.'], ['LEVEL', 'Loudness of this layer.']]),
     S('TOUCH', 'Touch response', 'yellow', 'sec3', 'How hard you play changes the sound. INITIAL = the hit, AFTER = pushing down.', [
        ['BRILLIANCE', 'Brighter when you play harder.'], ['LEVEL', 'Louder when you play harder.']]),
     S('PITCH', 'Tuning', 'grey', 'sec4', 'For both layers.', [['COARSE, FINE', 'Tune the whole synth.'], ['DETUNE CH II', 'Layer II a bit off: instant width.']]),
     S('FEET', 'Octaves', 'grey', 'sec5', 'Like organ stops.', [['I, II', '16\' (low) to 2\' (high), per layer.']]),
     S('SUB OSC', 'The sub oscillator', 'purple', 'sec6', 'An LFO for everything: vibrato, wah, tremolo.', [
        ['FUNCTION', 'The shape: sine, saw, square, random …'], ['SPEED', 'How fast.'], ['VCO, VCF, VCA', 'How much it moves pitch, filter, volume.']]),
     S('TOUCH 2', 'Touch response, master', 'yellow', 'sec8', 'The famous part: pressure bends and wobbles.', [
        ['P.BEND', 'Hit hard = pitch bend.'], ['SPEED, VCO, VCF', 'Pushing down = vibrato and wah.']]),
     S('KEYBOARD', 'Keyboard control', 'cyan', 'sec9', 'Low notes and high notes can sound different.', [['BRILLIANCE −/+', 'Low or high notes brighter.'], ['LEVEL −/+', 'Low or high notes louder.']]),
     S('BALANCE', 'Balance', 'grey', 'sec7', 'The two layers against each other.', [['MIX', 'Layer I or layer II louder.'], ['BRIL., RESO.', 'One layer brighter; one layer with more resonance.']]),
     S('GLIDE &amp; SUSTAIN', 'Glide and sustain', 'grey', 'sec10', 'Per layer.', [['PORTA / GLISS', 'Slide between notes: smooth or in semitone steps.'], ['SUSTAIN I, II', 'How long a layer rings on after you let go.']]),
     S('LOW SPLIT', 'Low split', 'yellow', 'sec17', 'A bass voice under your chords.', [['OCTAVE (OFF, 0, -1, -2)', 'One extra voice below the split point, the same sound, octaves down.'], ['SPLIT POINT, LEARN', 'Press it, then play the key where the split goes.']]),
     S('RING MOD', 'Ring modulator', 'red', 'sec11', 'Bells and robots.', [['DEPTH, SPEED', 'How much and how fast.'], ['ATTACK, DECAY', 'It can fade in and out per note.']]),
     S('CHORUS', 'Chorus', 'blue', 'sec12', 'Makes it wide and shiny.', [['ON, SPEED, DEPTH', 'Switch, speed, amount.']]),
     S('TREMOLO', 'Tremolo', 'blue', 'sec13', 'Volume wobble.', [['ON, SPEED, DEPTH', 'Switch, speed, amount.']]),
     S('SPACE 224', 'The hall', 'teal', 'sec14', 'A long dark hall after the Lexicon 224. Very rainy.', [
        ['PRE-DELAY, SIZE, DECAY', 'Gap before, size of the room, how long it rings.'], ['DAMPING', 'Bright or dark.'], ['MIX', 'Dry or wet.']]),
     S('PRESSURE', 'Where the pressure comes from', 'pink', 'sec15', 'Important if your keyboard has no aftertouch.', [
        ['SOURCE', 'CHANNEL, LAST note, SWELL (builds up the longer you hold) or MPE.'], ['SWELL, DEPTH', 'How fast and how much SWELL builds.']]),
     S('PERFORMANCE', 'Ribbon', 'pink', 'sec16', 'The CS-80\'s ribbon for slides.', [['RIBBON, TUNE', 'Drag it to slide the pitch. In STUDIO VIEW it\'s a big strip.']])],
    [{'icon': 'eye', 'title': 'STUDIO VIEW', 'text': 'Button bottom right. A mouse-friendly view: curves to drag, a touch matrix, a big ribbon. PANEL goes back.'},
     {'icon': 'hand', 'title': 'I + II', 'text': 'In STUDIO VIEW: every control moves both layers at once.'}, ZOOM, SIZE, PHONE],
    [{'icon': 'hand', 'warn': True, 'title': 'Play with pressure', 'text': 'Without it, it\'s just a nice synth. With it, it cries. Like me.'},
     {'icon': 'ear', 'warn': True, 'title': 'SPACE at full', 'text': 'Everything turns into rain. Long notes get very long.'}, LOST, SAVEIT],
    [{'summary': 'The buttons under the small screen', 'rows': [['UP / DOWN', 'Next / previous patch'], ['ENTER', 'The patch list'], ['CANCEL', 'The menu: voices, times, mod wheel, bend'], ['SHIFT', 'Save (WRITE)'], ['PANEL', 'Load INIT, an empty patch']]},
     {'summary': 'The Blade Runner patches', 'rows': [['Where from?', 'Vangelis never published his settings. MAIN TITLES, END TITLES, TEARS IN RAIN and friends are built from what is known about his sound, and by ear.'], ['Tip', 'Play them with aftertouch or SWELL.']]}],
    env='adsr', sec_text='Two layers on top, the master row in the middle, the expander at the bottom.',
    disclaimer='DR34MLESS by swtdr34mz. An independent tribute; Deckard\'s Dream is a product of Black Corporation, CS-80 of Yamaha. Neither has anything to do with this plugin.')

# ================================================================================================ DRUMFRUIT ===
M['drumfruit'] = manual('drumfruit', 'DRUMFRUIT INSECT',
    'A 10-voice drum machine in the spirit of the Arturia DrumBrute Impact: kick, snares, toms, hats, cymbal, cowbell, an FM drum, 64 patterns and a touch strip. Plus a reverb plate.',
    'Hi. I\'m <b>P0TI</b>. A drum machine. Ten drums, all hit all day. Nobody asks how the drums feel. Nobody asks how I feel either.',
    [{'no': 'STEP 1', 'title': 'Load it', 'text': 'Put DRUMFRUIT INSECT on an instrument track. It\'s under the maker <b>swtdr34mz</b>.'},
     {'no': 'STEP 2', 'title': 'Press play', 'text': 'Start your DAW. With <b>Sync</b> on, the pattern plays along. Bank A has 16 ready-made beats.', 'img': 'transport'},
     {'no': 'STEP 3', 'title': 'Click a pad', 'text': 'The big black pads play the drums. Then turn <b>Decay</b> on the Kick. Boom. Longer boom.'}],
    [S('TRANSPORT', 'Tempo and play', 'red', 'transport', 'The black box bottom left.', [
        ['Tempo / Value', 'The red display. Turn Rate to change it.'], ['● ■ ▶', 'Record, stop, play.'],
        ['Shift + Rec', 'Record unquantized: exactly as you play.'], ['Sync', 'SYNC: follows the DAW. FREE: its own clock. PADS: no sequencer, just drums.']]),
     S('EDIT', 'Erase, copy, save', 'grey', 'edit', 'One mouse, so these buttons wait for your next click.', [
        ['Erase + pad', 'Clears that drum\'s track. Erase + step: just that step.'], ['Copy + pad + pad', 'Copies one drum\'s track to another.'],
        ['Save', 'Remembers the pattern. Shift + Save: the bank.'], ['Last Step + step', 'Pattern length.'], ['<< >>', 'Pages of a long pattern. Shift + >>: doubles it.']]),
     S('OUTPUT', 'Output circuit', 'orange', 'output', 'The end of the line.', [['Distortion, On', 'Dirt for everything.'], ['Master Volume', 'Loudness.']]),
     S('MODES', 'Modes', 'purple', 'modes', 'What the 16 step buttons do right now.', [
        ['Step', 'The steps of the selected drum. Click to set, click again to clear.'], ['Accnt', 'Accents of the selected drum.'],
        ['Ptrn / Bank', 'Steps pick a pattern / a bank (A-D).'], ['Song', 'Each step adds a pattern to a chain.'],
        ['Swing, Random', 'Groove and chaos. Current Track: only for the selected drum.']]),
     S('STEPS', 'The 16 steps', 'yellow', 'steps', 'Your beat. Lit = it plays.', [
        ['Shift + 1-5', 'Time: 1/8, 1/8T, 1/16, 1/16T, 1/32.'], ['Shift + 9', 'Strip as roller or looper.'], ['Shift + 16', 'Polyrhythm: each drum its own length.']]),
     S('STRIP', 'The touch strip', 'pink', 'strip', 'Hold it while it plays.', [['Roller', 'Rolls the selected drum: 1/4 to 1/32. Instant drum fill.'], ['Looper', 'Loops a bit of the pattern. Stutter.']]),
     S('DRUMS', 'The instruments', 'teal', 'instruments', 'Three knobs per drum, more or less.', [
        ['Kick, Snare 1, Snare 2', 'Decay, Pitch or Tone, Level.'], ['Tom Hi / Low, Cym / Cow', 'Type picks which one the pad plays.'],
        ['Closed Hat, Open Hat', 'The closed hat stops the open one, like a real hi-hat.'], ['FM Drum', 'Metallic. Mod Pitch, FM Amt, Decay, Carrier Pitch.']]),
     S('PADS', 'Pads and Color', 'orange', 'pads', 'Click to play. The orange line is Color.', [
        ['Pad', 'Plays the drum and selects it.'], ['Color (hold)', 'The pads play a second flavour: Drive, Body, Clap, Pitch Env …'], ['Shift + pad', 'Select without playing.']]),
     S('LEFT', 'Metronome, mute, solo', 'grey', 'left', 'Left column.', [['METRONOME', 'Click track and its volume.'], ['Mute / Solo', 'Lit: pads switch drums out / in.'], ['Shift', 'Latches: click it, then the second button.']]),
     S('VIBE', 'ORIGINAL | VIBE', 'cyan', 'vibe', 'A plate screwed on below. Not on the real one.', [
        ['VIBE', 'Wakes the plate. ORIGINAL: it sleeps. Relatable.'], ['MASTER FILTER', 'Cutoff, Reso, LP / BP / HP over everything.'],
        ['REVERB', 'Decay, Return, and a send for each drum.']])],
    [{'icon': 'drum', 'title': 'MIDI notes', 'text': 'Kick 36 up to FM Drum 45. Add 12 for the Color version. Velocity 100+ = accent.'},
     {'icon': 'save', 'title': 'Your project keeps it', 'text': 'Sounds, all 64 patterns and the song are saved with your DAW project.'}, SIZE, PHONE],
    [{'icon': 'hand', 'warn': True, 'title': 'Shift latches', 'text': 'Click Shift, then the other button. It lets go by itself. Don\'t hold it. Nobody holds anything here.'},
     {'icon': 'fire', 'warn': True, 'title': 'Distortion + VIBE reverb', 'text': 'Loud and long. Turn down first.'}, LOST],
    [{'summary': 'The MIDI drum map', 'rows': [['36 / 37 / 38', 'Kick, Snare 1, Snare 2'], ['39 / 40', 'Tom Hi, Tom Low'], ['41 / 42', 'Cymbal, Cowbell'], ['43 / 44', 'Closed Hat, Open Hat'], ['45', 'FM Drum'], ['48-57', 'The same with Color (the cowbell has none)']]},
     {'summary': 'The sequencer in numbers', 'rows': [['Patterns', '64 (banks A-D), up to 64 steps'], ['Per step', 'Accent, Color, 1-4 repeats, timing shift'], ['Swing', '50-75 %, per pattern or per drum']]}],
    sec_text='From the top: the drums, the pads, the modes and steps, the transport, and the plate underneath.',
    env=None, cc74=False, disclaimer='DRUMFRUIT INSECT by swtdr34mz. An independent tribute; DrumBrute Impact is a product of Arturia, who have nothing to do with this plugin.')

# ================================================================================================= COLLAPSE ===
M['collapse-vst'] = manual('collapse-vst', 'COLLAPSE',
    'A physics drum machine: eight bodies of mass, springs and metal that get struck, ring and push each other through a web. No samples. 64 steps, PERFORM pads, MUTATE. It started life as a mod for the M-Vave FM-1.',
    'Hi. I\'m <b>P0TI</b>. This one doesn\'t play drums. It builds them. Out of springs and weights and metal. Then it hits them. Nobody builds me anything.',
    [{'no': 'STEP 1', 'title': 'Load it', 'text': 'Put COLLAPSE on an instrument track. It\'s under the maker <b>swtdr34mz</b>.'},
     {'no': 'STEP 2', 'title': 'Press play', 'text': 'The big triangle top left, or just start your DAW: COLLAPSE plays along with it.', 'img': 'transport'},
     {'no': 'STEP 3', 'title': 'Turn MASS', 'text': 'The dial next to the big glass. Light: nervous. Heavy: slow, deep, dirty. Then CHAOS. Then you\'re lost. Welcome.'}],
    [S('TRANSPORT', 'Play and patterns', 'red', 'transport', 'The little pod top left.', [
        ['▶ / ■', 'Play and stop (the DAW\'s transport wins while it plays).'], ['◀ ▶', 'The 16 pattern slots. A new one starts on the next beat.'],
        ['PERFORM', 'The steps turn into live pads. Hold one, its effect lasts while you hold.']]),
     S('LENS', 'The big glass', 'green', 'lens', 'The brain of it. It floats. I sink.', [
        ['Top', 'The pattern, the tempo, playing or not.'], ['Bottom', 'The knob you just turned, its sweet spot in big letters. Otherwise MASS and CHAOS.']]),
     S('MACROS', 'MASS and CHAOS', 'teal', 'macros', 'Two dials for the whole web of springs.', [
        ['MASS', 'The web\'s weight. Light: fast, nervous jumps. Heavy: slow swings, deeper, dirtier.'],
        ['CHAOS', 'Who is tied to whom (chain, ring, star, mesh) and how hard every hit pushes the others.']]),
     S('POD', 'The tabs and their knobs', 'cyan', 'pod', 'Pick a tab, get four knobs. For the picked instrument, or the whole beat.', [
        ['SOUND', 'The body: KICK tune, punch, decay, dirt; SNARE snap; HATS metal; GLITCH rate, crush; BASS and STRING play notes; PLATE size and warp.'],
        ['ENGINE', 'After the body: FM, GRAIN, FILTER and its own CHAOS.'], ['EXCITE', 'How it\'s struck: mallet, pluck, bow or brush. Hardness, position, bounce.'],
        ['MOTION', 'A slow movement on one of its knobs, or its pitch.'], ['WEB', 'The springs themselves: tension, damping, reach, and drift off the grid.'],
        ['MASTER', 'The whole beat: drive, space, pitch, glitch.'], ['MUTATE', 'Live surgery on the pattern: erode, morph, entangle, ripple.'],
        ['MIX', 'WIDTH (real stereo from the physics), GLUE (bus compressor and tape), WEIGHT (warm low end), VOLUME.'], ['CLOCK', 'Tempo when the DAW is stopped, and swing.']]),
     S('SIDE', 'LEVEL, LENGTH, LINK', 'grey', 'side', 'The three small eyes on the right. For the picked instrument.', [
        ['LEVEL', 'How loud it is.'], ['LENGTH', 'Its track: 1 to 64 steps. Different lengths per track: polymeter.'], ['LINK', 'How firmly it\'s tied into the web. APART: nothing pushes it.']]),
     S('INSTRUMENTS', 'The eight bodies', 'orange', 'instruments', 'Click one to pick it: the steps and the knobs follow.', [
        ['KICK, SNARE, HATS', 'The usual suspects. Built from springs.'], ['GLITCH, PERC', 'Stutter and tick, toms and bells.'],
        ['BASS, STRING', 'They play notes: BASS on the steps, STRING from MIDI too.'], ['PLATE', 'A struck metal sheet. Gong to bell.'], ['MUTE', 'Under each one. Silence. I know it well.']]),
     S('STEPS', 'The sequencer', 'yellow', 'steps', 'The picked instrument\'s track.', [
        ['Click', 'A hit on or off. Right-click: an accent (brighter).'], ['1-16 … 49-64', 'The four pages of a long track.'], ['Cyan', 'The step playing now.']]),
     S('PATTERN', 'Pattern window', 'purple', 'pattern', 'Bottom right.', [
        ['Name', 'Click it for the list of all 16 slots.'], ['SAVE / LOAD', 'Pattern files in Documents/COLLAPSE/Patterns.'], ['RESET', 'This slot back to its factory pattern.']])],
    [{'icon': 'drum', 'title': 'MIDI notes', 'text': 'General MIDI drums: kick 36, snare 38, hats 42 … STRING plays from note 60 up.'},
     {'icon': 'save', 'title': 'Your project keeps it', 'text': 'All 16 patterns and every knob are saved with your DAW project.'},
     {'icon': 'list', 'title': '8 outputs', 'text': 'Every instrument on its own stereo out, for your mixer.'}, SIZE, ZOOM],
    [{'icon': 'ear', 'warn': False, 'title': 'Ears first', 'text': 'Nothing keeps ringing after STOP, harsh highs get tamed, the output stays under -3 dBFS. Your ears are safe. Mine are decorative.'},
     {'icon': 'fire', 'warn': True, 'title': 'CHAOS at full', 'text': 'Everything pushes everything. Wonderful mess. Start quiet.'}, LOST],
    [{'summary': 'What the physics is', 'rows': [['Bodies', 'Masses on springs, computed sample by sample at 44.1 kHz, then resampled to your rate'], ['The web', 'Every hit pushes the bodies it is tied to'], ['Saturation', '16x oversampled, no aliasing']]},
     {'summary': 'Where it comes from', 'rows': [['Origin', 'COLLAPSE, a firmware mod for the M-Vave FM-1 by swtdr34mz'], ['The plugin', 'The same engine, sample for sample, plus PLATE, STRING and a mix section']]}],
    sec_text='From the top left: the transport, the big glass, MASS and CHAOS, the tabs with their knobs, then the instruments and the sequencer.',
    env=None, cc74=False, disclaimer='COLLAPSE by swtdr34mz. An original creation, born as an FM-1 mod.')

# ==================================================================================================== F1VE ===
M['fake5'] = manual('fake5', 'F1VE',
    'A 5 or 10-voice polysynth in the spirit of the Sequential Take 5: two shape-morphing oscillators, FM, a ladder filter, an effect and a plate reverb. Reads and writes Take 5 SysEx.',
    'Hi. I\'m <b>P0TI</b>. This one is a Take 5. Five voices. I have one voice, and nobody hears it. Let\'s go.',
    [{'no': 'STEP 1', 'title': 'Load it', 'text': 'Put F1VE on an instrument track. It\'s under the maker <b>swtdr34mz</b>. There are no keys on the panel: play it from your keyboard or the DAW.'},
     {'no': 'STEP 2', 'title': 'Pick a sound', 'text': 'Press <kbd>&lt; preset &gt;</kbd> above the display, or the number buttons at the bottom.', 'img': 'sec2'},
     {'no': 'STEP 3', 'title': 'Turn CUTOFF', 'text': 'The big knob in the teal ring. Everybody turns it first. I would too, if I could turn things.'}],
    [S('LEFT', 'Big knobs on the left', 'grey', 'left', 'For the whole synth.', [
        ['VOLUME, OVERDRIVE', 'Loudness and dirt.'], ['VINTAGE', 'Every voice a bit different: drift, like an old synth.'],
        ['VOICE SPREAD', 'Each voice its own place in stereo. Wide.'], ['GLIDE', 'Notes slide into each other.']]),
     S('LFO', 'LFO 1 and 2', 'purple', 'sec0', 'Slow wobble. LFO 1 for all voices, LFO 2 for each voice.', [
        ['FREQUENCY, SHAPE', 'Speed and wave (LEDs show which).'], ['AMOUNT, DEST', 'How much, and where to.'], ['SYNC', 'Follows the tempo.']]),
     S('MOD', 'Modulation', 'purple', 'sec1', 'Anything moves anything. 16 slots.', [['SRC ASSIGN', 'Press, turn <b>select</b>: what moves.'], ['DEST ASSIGN', 'Press, then touch the knob it should move.']]),
     S('DISPLAY', 'Settings and memory', 'cyan', 'sec2', 'The screen in the middle.', [
        ['program, global', 'The menus. <b>select</b> picks a line, <b>value</b> sets it.'], ['write', 'Saves your sound.'],
        ['compare', 'The saved version, for comparison.'], ['load syx', 'Loads sounds from a real Take 5 file.']]),
     S('CLOCK', 'Clock', 'red', 'sec4', 'Tempo for arp, LFOs and delays.', [['BPM, CLK DIVIDE', 'Speed and note length.'], ['TAP TEMPO', 'Click in the beat.']]),
     S('ARP', 'Arpeggiator', 'yellow', 'sec5', 'Hold a chord, it plays the notes one by one.', [['ON', 'On / off.'], ['OCTAVE, MODE, REPEAT', 'How far, which order, how often.']]),
     S('EFFECT', 'Effect and reverb', 'teal', 'sec6', 'Twelve effects, then a plate reverb.', [
        ['TYPE', 'Delay, chorus, flanger, phaser, tape, ring mod, rotating speaker, lo-fi …'], ['TIME, DEPTH/MIX, FBACK/MISC', 'Depends on the type.'],
        ['REVERB: MIX, DAMPING, PREDELAY, DECAY, TONE', 'Up to half a minute of decay. Plenty of time to think.']]),
     S('OSCILLATORS', 'The two oscillators', 'blue', 'sec7', 'Where the sound starts.', [
        ['OCTAVE, PITCH', 'Range and tuning.'], ['SHAPE', 'Turns smoothly: sine, saw, square, thin pulse.'], ['SYNC 2>1', 'Osc 2 follows osc 1: a hard, ripping sound.']]),
     S('MIXER', 'The mixer', 'blue', 'sec8', 'Who is how loud.', [['OSC 1, OSC 1 SUB, OSC 2', 'Levels. SUB = one octave down.'], ['NOISE', 'Pink to white.'], ['FM 2>1', 'Osc 2 bends osc 1: bells and metal.']]),
     S('FILTER', 'The filter', 'orange', 'sec9', 'The big knob in the teal ring.', [['CUTOFF', 'Bright or dark.'], ['RESONANCE', 'The whistle.'], ['DRIVE', 'Growl before the filter.']]),
     S('ENVELOPES', 'The envelopes', 'green', 'sec10', 'How a note starts, holds and ends.', [
        ['ATTACK DECAY SUSTAIN RELEASE', 'The usual four. Picture below.'], ['AMOUNT, VELOCITY', 'How much, and does playing harder do more.'],
        ['ENV ROUTING', 'Which envelope goes to filter, amp or aux.']]),
     S('BOTTOM', 'The bottom row', 'grey', 'bottom', 'Play and programs.', [
        ['UNISON, HOLD', 'All voices on one note (CHORD memory too); hold notes.'], ['TRANSPOSE, LOW SPLIT', 'Shift the keyboard; low keys go lower.'],
        ['BANK, 1-16', 'Pick a program.'], ['VOICES 5 / 10, HOST SYNC', 'Voice count; follow the DAW\'s tempo.']])],
    [{'icon': 'syx', 'title': 'LOAD SYX', 'text': 'Got a real Take 5? Its .syx files become your programs here.'},
     {'icon': 'save', 'title': 'SAVE SYX', 'text': 'And back: send your sound to a Take 5 as an edit buffer. Nothing there gets overwritten.'},
     {'icon': 'syx', 'title': 'TAKE 5 (hardware link)', 'text': 'Bottom right, next to the ?. Plug in your real Take 5, CONNECT, then <b>GET</b> its sounds (one, a bank, all) into a library, <b>LOAD</b> them here, <b>PLAY</b> or <b>WRITE</b> them back. <b>FOLLOW</b>: turn a knob here, the Take 5 turns too. Finally someone listens to me.'}, ZOOM, SIZE, PHONE],
    [{'icon': 'ear', 'warn': True, 'title': 'OVERDRIVE + DRIVE + RESONANCE', 'text': 'All up: it growls. Your speakers may growl back.'},
     {'icon': 'voices', 'warn': True, 'title': '10 voices', 'text': 'Twice the voices, twice the CPU. QUALITY ECO in global helps.'}, LOST, SAVEIT],
    [{'summary': 'The 12 effect types', 'rows': [['Delays', 'Delay Stereo, BBD, Tape 1, Tape 2'], ['Modulation', 'Chorus, Flanger, Phaser, Rotating Speaker'], ['Other', 'HP Filter, Distortion, Ring Mod, Lo-Fi']]},
     {'summary': 'ENV ROUTING', 'rows': [['Filter / Amp', 'ENV 1 filter, ENV 2 volume'], ['Aux / Filter+Amp', 'ENV 2 does both, ENV 1 is free for the mod matrix'], ['Aux / Filter+Gate', 'ENV 2 on the filter, volume just on/off']]}],
    env='adsr', sec_text='The panel of the Take 5 desktop module. Click a section\'s name to zoom.',
    disclaimer='F1VE by swtdr34mz. An independent tribute; Take 5 is a product of Sequential, who have nothing to do with this plugin. No Sequential sounds included.')

# ================================================================================================== FIKH-ST ===
M['fikh-st'] = manual('fikh-st', 'FIKH-ST',
    'A drone, bass and texture synth: the FM-1 mod FIKH-S as a plugin, after the concept of the Forge TME VHIKK X. 22 algorithms, a delay with a frequency shifter, an ambient reverb.',
    'Hi. I\'m <b>P0TI</b>. This one makes drones. Long, endless sounds that never stop. I get it. I really do.',
    [{'no': 'STEP 1', 'title': 'Load it', 'text': 'Put FIKH-ST on an instrument track. It\'s under the maker <b>swtdr34mz</b>.'},
     {'no': 'STEP 2', 'title': 'Pick an algorithm', 'text': 'Click the red display for the list, or scroll on it. 22 different machines in one.', 'img': 'center'},
     {'no': 'STEP 3', 'title': 'Hold a key, press HOLD', 'text': 'Then turn <b>MORPH</b> and <b>FIELD</b> slowly. Go make a coffee. It keeps going. That\'s the point.'}],
    [S('GENERATOR', 'The sound source', 'red', 'source', 'Left: what the algorithm makes. Each algorithm uses these knobs its own way; the display tells you which one you\'re in.', [
        ['WARP, SPAN', 'Bend and spread the sound.'], ['MORPH', 'The big one: moves through the algorithm\'s sounds. Mod wheel pushes it up.'],
        ['FIELD', 'Filter and shaper. CC 74 moves it.'], ['FUSE', 'Blends the parts together.'], ['DRIFT', 'Slow, analog-style wandering.']]),
     S('ALGORITHM', 'The middle', 'red', 'center', 'Pick the machine, roll the dice.', [
        ['SELECT', 'The rotary switch: algorithm 1-9 in its bank. Drag, scroll or click a number.'], ['BANK 1-3', 'Bank 1, 2 or 3. Bank 3 has four algorithms.'],
        ['SEED', 'A random "throw" (#000-#127): a new variation.'], ['SCAN', 'Moves through the variation.']]),
     S('PROCESSOR', 'The processor', 'orange', 'proc', 'Right: a stereo delay with a frequency shifter in the loop. Weird in a good way. The lamps show which processor the algorithm uses.', [
        ['MIX, FEED', 'How much, and how often it repeats.'], ['FORM', 'The big one: the character, from metal to fog.'],
        ['TIME', 'Delay time.'], ['CELL', 'The frequency shift: fine in the middle, wild at the ends.']]),
     S('VCA / MOTION', 'Volume', 'green', 'sec0', 'How notes start and stop.', [
        ['ATTACK, RELEASE', 'Fade in, fade out.'], ['GLIDE', 'Notes slide.'], ['WIDTH', 'Stereo width.'], ['LEVEL', 'Loudness.']]),
     S('PERFORM', 'Perform', 'yellow', 'sec1', 'The fun buttons.', [
        ['HOLD', 'Volume stays open: a drone. Keys only change the pitch.'], ['FREEZE', 'Everything holds what it has. Forever. Lucky.'],
        ['DICE', 'New SEED and SCAN. With Shift: more knobs too.'], ['INIT', 'The algorithm back to its start.'],
        ['1-8, STORE', 'Snapshots: STORE, then a number. A number brings it back.'], ['TIME GLOBAL', 'One TIME for all algorithms.']]),
     S('VERB', 'The reverb', 'teal', 'sec2', 'Five moods. DREAM, DARK, RISE, LIGHT, RAIN. I\'m mostly DARK.', [
        ['MIX, DECAY', 'How much, how long.'], ['X', 'The mode\'s special knob.'], ['FILTER', 'Bright or dark.'], ['DEPTH, RATE', 'Wobble.'], ['STRETCH', 'Longer, slower tails.']]),
     S('LFO 1-4', 'Four LFOs', 'purple', 'sec3', 'Each LFO moves any knob.', [
        ['Small display', 'Click or scroll: pick the target knob.'], ['RATE, DEPTH', 'Speed; amount in both directions.'],
        ['SINE … DRIFT', 'The shape. SYNC: in time with your DAW.'], ['Orange lamp', 'On a moving knob: where it is right now.']])],
    [{'icon': 'dice', 'title': 'DICE', 'text': 'Out of ideas? Press DICE. I do this with my life. No button, though.'},
     {'icon': 'list', 'title': 'DAW programs', 'text': 'The 22 algorithms are also programs 01-22 in your DAW.'}, SIZE, PHONE],
    [{'icon': 'ear', 'warn': True, 'title': 'FEED high + FREEZE', 'text': 'It builds up. Keep a hand on LEVEL.'},
     {'icon': 'clock', 'warn': True, 'title': 'HOLD never stops', 'text': 'That\'s a feature. Press HOLD again to let go.'}, LOST],
    [{'summary': 'MIDI', 'rows': [['Notes', 'All channels, mono, the last one wins'], ['Pitch bend', '±2 semitones'], ['Mod wheel', 'Pushes MORPH up'], ['CC 74', 'Moves FIELD around its knob']]},
     {'summary': 'LFO shapes', 'rows': [['SINE, TRIANGLE, SAW, RAMP, SQUARE', 'The classics'], ['S&amp;H', 'Random steps'], ['DRIFT', 'Slow random wandering'], ['RATE', '0.02-20 Hz, or synced: 16 bars to 1/32']]}],
    sec_text='Top: generator, algorithm, processor. Below: volume, perform, reverb, then four LFOs.',
    env=None, disclaimer='FIKH-ST by swtdr34mz. Not by Forge TME or Walrus Audio; no code, sound or artwork of theirs is in it.')

# ================================================================================================ SCH1T ===
M['gala_sh-1t'] = manual('gala_sh-1t', 'SCH1T',
    'A three-tone virtual analog synth in the spirit of the Roland GAIA SH-01, rebuilt as a trance machine: super saws, a 32-step trance gate, AIR PAD, a phrase recorder. No SHIFT key.',
    'Hi. I\'m <b>P0TI</b>. This one is for trance. Everyone hands up, euphoria, the drop. I\'ll be over here. Not dropping.',
    [{'no': 'STEP 1', 'title': 'Load it', 'text': 'Put SCH1T on an instrument track. It\'s under the maker <b>swtdr34mz</b>.'},
     {'no': 'STEP 2', 'title': 'Pick a sound', 'text': 'BANK A-H and NUMBER 1-8 at the top, or <kbd>&lt;</kbd> <kbd>&gt;</kbd>. 64 sounds: leads, super saws, pads, gates.', 'img': 'top'},
     {'no': 'STEP 3', 'title': 'Hold a chord', 'text': 'Start your DAW and hold a chord. With TRANCE GATE on, it chops in time. Instant 1999.'}],
    [S('TOP', 'Circuit mod and programs', 'orange', 'top', 'The top row.', [
        ['CIRCUIT MOD', 'Makes it an old machine: each voice a bit off, hiss, hum. AGE, DRIFT, NOISE.'], ['BANK, NUMBER', 'Pick a patch.'],
        ['WRITE, INIT', 'Save your sound; start from an empty one.'], ['32 VOICES, HOST SYNC', 'Voice count; follow the DAW\'s tempo.']]),
     S('AIR PAD', 'AIR PAD', 'red', 'sec0', 'Move the mouse over the black pad: it\'s your hand.', [['PITCH, VOLUME, ASSIGN', 'What your hand changes.'], ['ASSIGN TARGET', '33 choices: cutoff, resonance …'], ['POLARITY', 'Up or down.']]),
     S('TONE', 'Three tones', 'green', 'sec1', 'Three complete synths per voice. SELECT picks which one the knobs change.', [
        ['SELECT', 'Which tone you edit. Shift-click: several at once.'], ['ON', 'Switch a tone on or off.'], ['COPY', 'Copy one tone to another.']]),
     S('LFO', 'The LFO', 'blue', 'sec2', 'Wobble for the selected tone.', [['SHAPE, RATE', 'Wave and speed.'], ['TEMPO SYNC, KEY TRIG', 'In time; restart with each note.'], ['FADE TIME', 'Fades in.'], ['PITCH, FILTER, AMP, PAN', 'How much it moves each.']]),
     S('OSC', 'The oscillator', 'orange', 'sec3', 'Where the sound starts.', [
        ['WAVE', 'SAW, SQUARE, PULSE, TRI, SINE, NOISE, SUPER SAW.'], ['VARIATION 1-3', 'Three versions of each wave.'],
        ['PITCH, DETUNE', 'Tuning.'], ['PW, PWM', 'Pulse width and its wobble.'], ['MOD (TONE 2 &gt; 1)', 'SYNC or RING from tone 2.'], ['A, D, ENV DEPTH', 'The pitch envelope.']]),
     S('FILTER', 'The filter', 'orange', 'sec4', 'Bright or dark.', [['MODE', 'LPF, HPF, BPF, PKG, BYPASS.'], ['SLOPE', '-12 or -24 dB: soft or steep.'], ['CUTOFF, RESO', 'Brightness and whistle.'], ['KEY FOLLOW, ENV VEL', 'High notes brighter; harder = brighter.'], ['A D S R, DEPTH', 'The filter envelope.']]),
     S('AMP', 'Loudness', 'orange', 'sec5', 'Volume over time.', [['LEVEL, PAN', 'Loudness and place.'], ['VELOCITY', 'Harder = louder.'], ['A D S R', 'The volume envelope.']]),
     S('EFFECTS', 'Effects', 'red', 'sec6', 'Click a name to edit it; the four knobs follow.', [
        ['DIST / FUZZ / BIT CRASH', 'Dirt.'], ['FLANGER / PHASER / PITCH SH.', 'Movement.'], ['DELAY / PAN DELAY', 'Echoes (TEMPO SYNC).'], ['REVERB, LOW BOOST', 'Room; more bass.'], ['EFX ON', 'All effects on/off.']]),
     S('MOD LFO', 'Mod LFO', 'blue', 'sec7', 'The LFO for the modulation lever (bottom left).', [['SHAPE, RATE, TEMPO SYNC', 'Wave and speed.'], ['PITCH, FILTER, AMP, PAN', 'What the lever moves.']]),
     S('PERFORM', 'Perform', 'grey', 'sec8', 'How it plays.', [['MONO, LEGATO, PORTAMENTO', 'One note; smooth; slide.'], ['KEY HOLD', 'Notes keep ringing.'], ['BEND UP/DOWN', 'Pitch bend range.'], ['OCTAVE, TRANSPOSE, TEMPO, TAP', 'Shift and speed.']]),
     S('TRANCE GATE', 'Trance gate', 'cyan', 'sec9', 'The famous chopping. Up to 32 steps.', [
        ['ON, 1 2 3', 'Switch it on, and on which tones.'], ['PATTERN', '40 ready-made gates. Or draw your own.'],
        ['Draw', 'Drag = level, Alt-click = tie, Shift-click = rest.'], ['RATE, LENGTH, SWING', 'Speed, steps, groove.'], ['ATTACK, RELEASE, DEPTH, FILTER', 'Soft or hard steps; how deep; opens the filter too.']]),
     S('ARPEGGIO', 'Arpeggio', 'yellow', 'sec10', '64 patterns, A1 to H8.', [['ON', 'On / off.'], ['The grid', 'Pick a pattern: up, down, random, trance pedal, bass …']]),
     S('PHRASE REC', 'Phrase recorder', 'pink', 'sec11', 'Record what you play, loop it.', [['REC, PLAY/STOP', 'Record after a one-bar count-in, play back.'], ['1-8', 'Eight phrases.'], ['LENGTH, ERASE, CLEAR', 'Bars, erase while held, clear all.']]),
     S('CONTROLLER', 'Bender and lever', 'grey', 'sec12', 'Bottom left. Play the notes from your keyboard or the DAW.', [['BENDER', 'Bends the pitch.'], ['MODULATION', 'Moves the MOD LFO.']]),
     S('LOW SPLIT', 'Low split', 'cyan', 'sec13', 'A bass under your chords: below the split one voice plays, same sound.', [['ON', 'Low split on or off.'], ['POINT', 'The split key. C3 to start with.'], ['OCTAVE', 'The bass an octave or two lower (or one up).']]),
     S('PUMP', 'Pump', 'cyan', 'sec14', 'The trance pump without a kick: the sound ducks in time.', [['ON', 'Pump on or off.'], ['DEPTH', 'How far it ducks.'], ['RATE', 'Every 1/2, 1/4 or 1/8.'], ['SHAPE', 'How fast it comes back.']]),
     S('OUTPUT', 'Output', 'grey', 'sec15', 'The end.', [['PATCH LEVEL, VOLUME', 'Patch loudness, master loudness.']])],
    [{'icon': 'hand', 'title': 'No SHIFT', 'text': 'Everything the GAIA hides under SHIFT has its own button here. You\'re welcome.'}, ZOOM, SIZE, PHONE],
    [{'icon': 'ear', 'warn': True, 'title': 'SUPER SAW × 3 tones', 'text': 'Three tones of super saw in 32 voices. Big. Very big. Turn down first.'},
     {'icon': 'voices', 'warn': True, 'title': '64 voices', 'text': 'Possible. Your CPU might have feelings about it.'}, LOST, SAVEIT],
    [{'summary': 'Filter modes', 'rows': [['LPF', 'Warm (most sounds)'], ['HPF', 'Thin'], ['BPF', 'Nasal'], ['PKG', 'A peak'], ['BYPASS', 'No filter']]},
     {'summary': 'Patch banks', 'rows': [['A-H', 'Leads, super saws, pads, basses, plucks and arps, trance gate, keys and bells, FX and retro'], ['Your own', 'WRITE saves to Documents / SCH1T / Patches']]}],
    env='adsr', sec_text='Each box is a section. Click its name to zoom.',
    disclaimer='SCH1T by swtdr34mz. An independent tribute; GAIA SH-01 is a product of Roland, who have nothing to do with this plugin.')

# =============================================================================================== HARTERMIST ===
M['hartermist'] = manual('hartermist', 'HARTERMIST',
    'A 6-voice polysynth in the spirit of the Dreadbox Artemis: two VCOs with one morphing WAVE, through-zero FM, an OTA filter, four effect pages, an arpeggiator and a poly sequencer.',
    'Hi. I\'m <b>P0TI</b>. This one is black and white. Like my mood. Sliders everywhere. I\'m a knob, so I take that personally.',
    [{'no': 'STEP 1', 'title': 'Load it', 'text': 'Put HARTERMIST on an instrument track. It\'s under the maker <b>swtdr34mz</b>.'},
     {'no': 'STEP 2', 'title': 'Pick a sound', 'text': 'Turn the big encoder on the right, or click the small display for the list.', 'img': 'right'},
     {'no': 'STEP 3', 'title': 'Move CUT', 'text': 'The big knob in VCF. Then try the WAVE knob. Everything breathes. Except me.'}],
    [S('LFO', 'LFO 1 and 2', 'purple', 'sec0', 'Two wobblers per voice. Sliders set how much they move.', [
        ['FADE IN, RATE', 'LFO 1 fades in slowly; its speed.'], ['XMOD, RATE', 'LFO 2 speeds up LFO 1: ratchets.'],
        ['1/2, WAV, SYNC', 'Which VCO; the shape; in time with the DAW.'], ['VCO, VCF', 'LFO 1 on the pitch and the filter.'], ['WAVE, PW', 'LFO 2 on the wave shape and pulse width.']]),
     S('VCO', 'The oscillators', 'grey', 'sec2', 'Two VCOs, one big WAVE knob morphing both.', [
        ['WAVE', 'Saw through square to triangle.'], ['SUB / OFF / NOISE', 'An octave down, nothing, or hiss.'], ['VCO1 / VCO2', 'The mix between them.'],
        ['VCO2, DTN', 'VCO 2 up or down; detune.'], ['GLD', 'Glide.'], ['PW', 'Pulse width (to silence, like the real one).'], ['FM, SYNC, ENV', 'VCO 2 bends VCO 1; hard sync; FM from the envelope.']]),
     S('VCF', 'The filter', 'orange', 'sec3', 'A warm low-pass, and a high-pass after it.', [
        ['CUT, RES', 'Bright or dark; the whistle.'], ['12DB, TRK', 'Softer slope; high notes brighter.'],
        ['HIGH PASS: CUT, RES', 'Takes away bass.'], ['ENV, FFM, NOISE', 'Envelope amount; VCO 2 or noise wobbles the filter fast.']]),
     S('ENV', 'The envelope', 'green', 'sec4', 'Four sliders: A D S R.', [['A D S R', 'Filter envelope. Picture below.'], ['VCA', 'Press: the sliders are the volume envelope. Hold: one for both.']]),
     S('MASTER', 'Master and spread', 'grey', 'master', 'Next to the logo.', [['MASTER', 'Loudness.'], ['SPREAD', 'Voices 1, 3, 5 left; 2, 4, 6 right.']]),
     S('CONTROL', 'The right side', 'cyan', 'right', 'Display, transport, effects.', [
        ['Encoder', 'Turn: next program. Press: the list.'], ['▶ ■ ●', 'Play, stop (twice: back to step 1), record / hold.'],
        ['MENU', 'Play mode, glide, mod matrix, MPE …'], ['SAVE', 'Your sound as your own program.'],
        ['DIST, MOD, DELAY, REV', 'Effect pages. Sliders 1-5 set them, the encoder picks the type.'], ['SEQ', 'Arp or sequencer page.']])],
    [{'icon': 'hand', 'title': 'Mod matrix', 'text': 'MENU → Mod Matrix → pick a source. Then just move knobs: a blue arc shows how much.'}, ZOOM, SIZE, PHONE],
    [{'icon': 'ear', 'warn': True, 'title': 'DIST at full', 'text': 'Fifteen kinds of distortion. All loud.'}, LOST, SAVEIT],
    [{'summary': 'Play modes', 'rows': [['POLY', '6 (or 8) voices'], ['TRI', 'Pairs: 3 or 4 notes, stacked'], ['DUO', '2 notes, 3 or 4 voices each'], ['UNISON', 'All on one note'], ['MONO', 'One note, one voice']]},
     {'summary': 'Effect types', 'rows': [['DIST', '15 kinds of clipping and folding'], ['MOD', 'Chorus, ensemble, flangers, phasers, pitch shifter, resonator'], ['DELAY', 'Stereo, ping-pong, BBD, random repeater'], ['REV', 'Small, large, huge, cloud, shimmer']]}],
    env='adsr', sec_text='Sliders and knobs, in sections. Click a section\'s name to zoom.',
    disclaimer='HARTERMIST by swtdr34mz. An independent tribute; Artemis is a product of Dreadbox, who have nothing to do with this plugin.')

# ============================================================================================== HEXENKESSEL ===
M['hexenkessel'] = manual('hexenkessel', 'HEXENKESSEL',
    'A 10-voice drum machine in the spirit of the Erica Synths × Hexinverter HexDrums: two kicks, the KESSEL, snare, clap, rim, hats, sampled cymbals, a compressor and a DJ filter. 256 patterns.',
    'Hi. I\'m <b>P0TI</b>. A witch\'s cauldron full of drums. Bubbling, hitting, smoking. I just sit on the panel. Stirring nothing.',
    [{'no': 'STEP 1', 'title': 'Load it', 'text': 'Put HEXENKESSEL on an instrument track. It\'s under the maker <b>swtdr34mz</b>.'},
     {'no': 'STEP 2', 'title': 'Pick a kit', 'text': 'The bar at the top: <kbd>◀</kbd> <kbd>▶</kbd> or click the name. 13 kits, from Black Forest Techno to Gabberhexe.', 'img': 'kitbar'},
     {'no': 'STEP 3', 'title': 'Press play', 'text': 'Start your DAW. Bank 1 has 16 ready-made patterns. Then turn the kick\'s <b>DECAY</b>. Boom. Longer boom.'}],
    [S('KICK A', 'Kick A', 'yellow', 'sec0', 'A VCO kick.', [['TUNE, SWEEP TIME, SWEEP DEPTH', 'The note and how it drops.'], ['DECAY', 'Short = punch, long = boom.'], ['CLICK, SUB', 'Attack click; extra low end.'], ['WAVE', 'Sine or square: clean or dirty.'], ['LEVEL', 'In the blue mixer strip, like every voice\'s.']]),
     S('KICK B', 'Kick B', 'yellow', 'sec1', 'The classic twin-T kick.', [['TUNE, DECAY, TONE, LEVEL', 'All you need.']]),
     S('KESSEL', 'The cauldron', 'yellow', 'sec2', 'Two oscillators and noise: toms, zaps, and at full decay, drones.', [['TUNE, DETUNE', 'Pitch of the two oscillators.'], ['OSC 1, OSC 2, BODY DECAY', 'Their levels and length.'], ['SWEEP TIME, SWEEP DEPTH', 'The pitch drop.'], ['CLICK, NOISE TONE, NOISE DECAY, NOISE LVL', 'The noise part.']]),
     S('SNARE', 'Snare drum', 'yellow', 'sec3', 'Body plus wires.', [['TUNE, DECAY', 'The drum body.'], ['CUTOFF, HP/BP, RESONANCE, TONE', 'The noise filter.'], ['BODY / WIRES', 'Body or rattle.']]),
     S('CLAP', 'Clap', 'yellow', 'sec4', 'With its own tiny reverb.', [['PITCH', 'Low = grainy, 8-bit.'], ['SUSTAIN, CUTOFF, BP/HP', 'Length and colour.'], ['REVERB, REVERB DECAY', 'Off, top or bottom; how long.']]),
     S('RIM', 'Rim / claves', 'yellow', 'sec5', 'Click and clack.', [['MODE', 'Rim high, low, or claves.'], ['CUTOFF, RESONANCE, LP/HP/BP', 'The filter.'], ['ENV DECAY, ENV AMOUNT', 'Filter movement.']]),
     S('HATS', 'Hi-hats', 'yellow', 'sec6', 'Closed and open.', [['PITCH', 'The metal an octave down or up.'], ['DECAY, CUTOFF, FILTER', 'Length and brightness.'], ['MODE', 'FADE, EXCL (closed stops open), INDEP.'], ['OH LEVEL, CH LEVEL', 'Open and closed loudness.']]),
     S('CYMBALS', 'Cymbals', 'yellow', 'sec7', 'Samples, made from scratch. Low pitch = crunchy.', [['CRASH / RIDE PITCH, DECAY', 'Per cymbal.'], ['SELECT', '10 sets.'], ['RIDE LOOP', 'Ride keeps ringing.']]),
     S('MASTER', 'Master', 'orange', 'sec8', 'Glue and dirt for everything.', [['GAIN, BLEND, THRESHOLD, RATIO, RESPONSE', 'The compressor. GR lights when it squeezes.'], ['MASTER DRIVE, BLEND', 'Distortion.'], ['DJ FILTER', 'Left: low pass. Right: high pass. Middle: off.'], ['VOLUME', 'The whole thing.']]),
     S('FUNCTIONS', 'Function buttons', 'grey', 'func', 'They light up; then the 16 keys do their job.', [['LAST, SCALE, DIR, SHUFFLE', 'Track length, speed, direction, groove.'], ['MUTE, SOLO, ROLL', 'With keys 1-10.'], ['CLEAR, RELOAD', 'Clear; back to the saved pattern (SHIFT: save it).']]),
     S('TEMPO', 'Tempo and DATA', 'red', 'tempo', 'The red display.', [['DATA', 'Turns the tempo, or the value of what you\'re editing.']]),
     S('PATTERN', 'Pattern, step options, bars', 'grey', 'modes', 'More jobs for the keys.', [['PATTERN, BANK, SONG, TAP', 'Pick patterns; chain them; play drums with the keys.'], ['ACCENT, RATCHET, ODDS, MICRO', 'Click a step to change it.'], ['BAR 1-4', 'Which 16 steps you see.']]),
     S('KEYS', 'The 16 keys', 'yellow', 'keys', 'Your beat. Click into a section first to pick its drum.', [['Click a key', 'Step on / off.'], ['SHIFT + 1-10', 'Pick a drum.']]),
     S('TRANSPORT', 'Start, record, tap', 'red', 'transport', 'Bottom left.', [['START / STOP', 'When the DAW is stopped.'], ['REC', 'Record what you play. SHIFT: unquantized.'], ['TAP TEMPO', 'Click the beat.']])],
    [{'icon': 'drum', 'title': 'MIDI notes', 'text': 'Notes 36-45 in panel order (Kick A 36 … Ride 45). Velocity 100+ = accent.'},
     {'icon': 'save', 'title': 'Kits', 'text': 'SAVE keeps the sound as your own kit. The patterns stay with the project.'}, ZOOM, SIZE, PHONE],
    [{'icon': 'fire', 'warn': True, 'title': 'Make-up gain +40 dB', 'text': 'The compressor\'s GAIN goes very far. Watch out.'},
     {'icon': 'clock', 'warn': True, 'title': 'KESSEL decay at the top', 'text': 'It drones. Forever. Relatable.'}, LOST],
    [{'summary': 'The sequencer in numbers', 'rows': [['Patterns', '256 (16 banks of 16), up to 64 steps'], ['Per track', 'Length, scale, direction, shuffle'], ['Per step', 'Accent, 1-8 ratchets, odds, microtiming'], ['Song', 'Up to 16 parts, each up to 9 times']]},
     {'summary': 'The 13 factory kits', 'list': [['Kits', [[k, ''] for k in ['HEXENKESSEL', 'BLACK FOREST TECHNO', 'GABBERHEXE', 'ACHT NULL ACHT', 'NEUN NULL NEUN', 'INDUSTRIE RUSS', 'MINIMAL NEBEL', 'ELECTRO RABE', 'KROETEN LOFI', 'DUB HOEHLE', 'DRONE SPUK', 'BESEN BREAKS', 'ZAP ZAUBER']]]]}],
    sec_text='Ten voices in yellow, their levels in the blue mixer strip, the sequencer underneath. Click a section\'s name to zoom.',
    env=None, cc74=False, disclaimer='HEXENKESSEL by swtdr34mz. Unofficial and independent: not affiliated with, endorsed or supported by Erica Synths or Hexinverter. HexDrums is a product of Erica Synths and Hexinverter.')

# ================================================================================================== HYDRATE ===
M['hydrate'] = manual('hydrate', 'DURST',
    'A wave-morphing polysynth in the spirit of the ASM Hydrasynth, 8 or 16 voices: three oscillators with 219 waves, four Mutants, two filters, five envelopes, five LFOs, eight macros, an arp and effects.',
    'Hi. I\'m <b>P0TI</b>. This one has 219 waves, 4 Mutants and a 32-slot mod matrix. It used to be called HYDRATE. Now it\'s DURST. I\'m thirsty too. For meaning.',
    [{'no': 'STEP 1', 'title': 'Load it', 'text': 'Put DURST on an instrument track. It\'s under the maker <b>swtdr34mz</b>. A song made with HYDRATE opens with DURST: same plugin, new name.'},
     {'no': 'STEP 2', 'title': 'Pick a sound', 'text': 'Turn the big <b>SELECT</b> encoder, press <kbd>◀</kbd> <kbd>▶</kbd>, or <b>BROWSE</b> by category.', 'img': 'patch'},
     {'no': 'STEP 3', 'title': 'Turn the macros', 'text': 'The eight <b>MACROS</b> in MASTER CONTROL, top right: each one changes the sound in a nice way. Someone thought about it. Not me.', 'img': 'macros'}],
    [S('SETUP', 'Setup', 'grey', 'setup', 'Set it once, forget it.', [['8 VOICES, 16 VOICES', 'Fewer notes at once, less CPU; more notes at once'], ['ECO, HIGH', 'CPU saver; best sound'], ['HOST SYNC', 'Arp and LFOs follow the DAW.'], ['PANIC', 'All notes off. For emergencies. I have one daily.'], ['LOW SPLIT', 'Below a key you play: a mono bass of its own.'], ['VOICE SPREAD', 'Each voice its own place in stereo, a little detune. Wide.'], ['MASTER VOLUME', 'Loudness.']]),
     S('PATCH', 'Patch', 'cyan', 'patch', 'The sounds.', [['SELECT', 'Step through sounds.'], ['PREV ◀, NEXT ▶', 'The sound before; the next sound'], ['BROWSE, SAVE', 'List by category; save your own'], ['INIT, RANDOM', 'Start empty; roll a new sound (SHIFT: only the open module)']]),
     S('MODULES', 'Modules', 'cyan', 'modules', 'One button per part of the synth. Click one: its pages open in CONTROL.', [
        ['OSC 1, OSC 2, OSC 3', '219 waves and WaveScan; the same, a second time; a third oscillator'],
        ['MUTANT 1, MUTANT 2, MUTANT 3, MUTANT 4', 'Bend osc 1: FM, sync, pulse warps, harmonics; bend it more; bend osc 2; bend it more'],
        ['RING-NOISE, MIXER', 'Ring mod and noise; levels, pans, filter routing'], ['FILTER 1, FILTER 2, AMP', 'The first filter; the second filter; the volume'],
        ['PRE-FX, DELAY, REVERB, POST-FX', 'An effect before; echoes; rooms; an effect at the end'],
        ['ENV 1, ENV 2, ENV 3, ENV 4, ENV 5', 'Envelope 1, on the filter; envelope 2, the volume; envelope 3; envelope 4; envelope 5'],
        ['LFO 1, LFO 2, LFO 3, LFO 4, LFO 5', 'LFO 1, on the filter; LFO 2; LFO 3; LFO 4; LFO 5']]),
     S('CONTROL', 'Control', 'cyan', 'control', 'The display and its eight knobs. This is where you edit everything.', [
        ['FIELD', 'One setting of the open page. Click it: its list of values.'], ['KNOB', 'Turns the field above it.'], ['BUTTON', 'Does what the field\'s button says (on/off, Edit …, Tap).'],
        ['HOME, EXIT', 'The macros; one step back'], ['PAGE UP, PAGE DOWN', 'The page before; the next page'], ['VOICE', 'Poly, mono, unison, glide, vibrato, scale.'],
        ['MACRO ASSIGN, MOD MATRIX', 'What the macros move; 32 mod slots'], ['PHONE', 'Your phone as a remote. Same Wi-Fi.']]),
     S('ARP', 'Arpeggiator', 'yellow', 'arp', 'Hold a chord, it plays the notes.', [['TEMPO, RATCHET, CHANCE, GATE', 'Speed, repeats, probability, note length.'], ['MODE, OCTAVE, DIVISION, SWING', 'Order, range, note value, groove.'], ['ON, LATCH, TRIPLET, TAP TEMPO', 'On; keep playing; triplets; click the tempo.'], ['EDIT', 'More arp settings.']]),
     S('FILTER', 'Filter', 'orange', 'filter', 'For Filter 1 or Filter 2 (buttons on the right). The line on top: its type, cutoff and resonance.', [['CUTOFF, RESONANCE', 'Bright or dark; the whistle.'], ['DRIVE / MORPH', 'Filter 1: drive. Filter 2: morphs LP-BP-HP.'], ['ENV 1, LFO 1', 'How much envelope 1 moves the cutoff; how much LFO 1 moves the cutoff'], ['FILTER 1 BUTTON, FILTER 2 BUTTON', 'The knobs turn filter 1; the knobs turn filter 2']]),
     S('MACROS', 'Macros', 'purple', 'macros', 'Eight knobs, each moving up to eight settings. The names come with the patch.', [['KNOB', 'The macro: turn it.'], ['BUTTON', 'Switches the macro\'s button value on or off.']])],
    [{'icon': 'dice', 'title': 'RANDOM', 'text': 'Every press a new sound, always playable. Instant inspiration. I tried pressing it on myself. Nothing.'}, ZOOM, SIZE, PHONE],
    [{'icon': 'ear', 'warn': True, 'title': 'Mutant feedback 150 %', 'text': 'It screams. On purpose. Turn down first.'},
     {'icon': 'voices', 'warn': True, 'title': '16 voices + HIGH', 'text': 'Lovely sound, hungry CPU. ECO helps.'},
     {'icon': 'hand', 'title': 'Was HYDRATE', 'text': 'Delete the old HYDRATE plugin, or your DAW lists it twice. The Mac installer does it for you. Your patches move over by themselves.'}, LOST, SAVEIT],
    [{'summary': 'Filter 1 types', 'rows': [['Ladder, Fat', 'LP 12 / 24 dB: warm'], ['MS20', 'LP / HP: aggressive'], ['3-Ler, Stn12', 'LP / BP / HP'], ['1 Pole, 8 Pole', 'Gentle / very steep'], ['Vowel', 'Talks: a, e, i, o, u']]},
     {'summary': 'Effects', 'rows': [['PRE-FX, POST-FX', 'Chorus, flanger, rotary, phaser, lo-fi, tremolo, EQ, compressor, distort'], ['DELAY', 'Mono, stereo, pan, LRC, reverse'], ['REVERB', 'Hall, room, plate, cloud; freeze']]}],
    sec_text='Seven areas. Click a section\'s name to zoom.',
    disclaimer='DURST by swtdr34mz. An independent tribute; Hydrasynth is a product of Ashun Sound Machines, who have nothing to do with this plugin.')

# ============================================================================================ KONSEQUENT 73 ===
M['konsequent-37'] = manual('konsequent-37', 'KONSEQUENT 73',
    'A mono bass synth in the spirit of the Moog Subsequent 37, paraphonic when you want: two oscillators and a sub, a ladder filter with MULTIDRIVE, looping envelopes, an arp, a sequencer and a big reverb.',
    'Hi. I\'m <b>P0TI</b>. This one makes bass. Heavy, warm, the kind you feel in your stomach. I have no stomach. I checked.',
    [{'no': 'STEP 1', 'title': 'Load it', 'text': 'Put KONSEQUENT 73 on an instrument track. It\'s under the maker <b>swtdr34mz</b>.'},
     {'no': 'STEP 2', 'title': 'Pick a sound', 'text': '<kbd>PREV</kbd> / <kbd>NEXT</kbd> at the top right, or click the display for the list.', 'img': 'display'},
     {'no': 'STEP 3', 'title': 'Play low', 'text': 'Play the low keys and turn <b>CUTOFF</b> and <b>MULTIDRIVE</b>. Your neighbours will hear it. Their problem.'}],
    [S('OSCILLATORS', 'Oscillators', 'blue', 'osc', 'Two of them, with a wave that turns smoothly.', [['OCTAVE, WAVE', 'Range; the wave from triangle to pulse.'], ['HARD SYNC', 'OSC 2 follows OSC 1: ripping.'], ['FREQUENCY, BEAT FREQ', 'OSC 2 tuning; slow beating.'], ['DUO MODE, KB CTRL', 'OSC 2 plays its own note: two-note chords.']]),
     S('MIXER', 'Mixer', 'blue', 'mixer', 'Push it past 10: warm saturation.', [['OSC 1, SUB, OSC 2, NOISE', 'Levels and on/off.'], ['FDBK', 'The mixer feeds back into itself. Growl.']]),
     S('FILTER', 'The ladder filter', 'orange', 'filter', 'The heart of the bass.', [['CUTOFF, RESONANCE', 'Bright or dark; the whistle.'], ['MULTIDRIVE', 'Dirt. Lots of it.'], ['SLOPE', '6, 12, 18 or 24 dB: soft to steep.'], ['EG AMT, KB TRACK', 'Envelope amount; high notes brighter.']]),
     S('ENVELOPES', 'Envelope generators', 'green', 'env', 'FILTER on top, AMP below.', [['ATTACK DECAY SUSTAIN RELEASE', 'The usual four.'], ['KNOB SHIFT', 'The knobs become DELAY, HOLD, VEL AMT, KB TRACK (blue labels).'], ['LOOP, SYNC, MULTI TRIG, RESET, LATCH', 'Loop like an LFO; in time; retrigger.']]),
     S('MOD 1 / 2', 'Two mod busses', 'purple', 'mod12', 'Wobble with a choice of target.', [['LFO RATE, SOURCE', 'Speed; TRI, SQR, SAW, RAMP, S+H or EG/PGM.'], ['PITCH AMT, PITCH OSC', 'Vibrato on OSC 1, both or OSC 2.'], ['FILTER AMT', 'Wah.'], ['DEST, MOD AMT', 'A third target of your choice.']]),
     S('GLIDE', 'Glide', 'grey', 'glide', 'Notes slide.', [['TIME', 'How long.'], ['OSC, TYPE', 'Which oscillators; the curve.'], ['GATED, LEGATO, ON', 'Only while held; only when notes overlap; on/off.']]),
     S('ARPEGGIATOR', 'Arpeggiator', 'yellow', 'arp', 'Hold keys, it plays them in turn.', [['ON, LATCH', 'On; keep playing after you let go.'], ['RATE, SYNC', 'Speed, or in time with the DAW.'], ['RANGE, BACK/FORTH, INVERT', 'Octaves; direction; upside down.'], ['PATTERN', 'UP, DWN, ORDR, RND, REC, SEQ.']]),
     S('OUTPUT', 'Output', 'grey', 'out', 'The end.', [['VOLUME, FINE TUNE', 'Loudness, tuning.'], ['KB OCTAVE', 'Shift your keyboard.'], ['ALL OFF', 'Stops every note.']]),
     S('ARP / SEQ', 'The sequencer', 'yellow', 'seq', '64 steps.', [['REC', 'Keys you play become steps (on the arp, PATTERN = REC).'], ['REST, TIE, CLEAR', 'A pause; a held note; start over.'], ['GATE LENGTH, SWING, CLOCK DIV', 'Note length, groove, speed.'], ['SEQ + ON', 'Plays it; a key transposes.']]),
     S('MOD CONTROL', 'Mod 1 / 2 control', 'purple', 'modctl', 'Who scales the mod busses.', [['MOD WHEEL, VELOCITY, AFTERTOUCH', 'How much each opens the bus.'], ['PGM SOURCE, PGM DEST', 'The programmable source and target.']]),
     S('EG EXTRAS', 'Envelope extras', 'green', 'egx', 'Fine print.', [['EXP ATTACK', 'A curved attack.'], ['CLOCK DIV', 'Envelope times in note values when synced.']]),
     S('KEYBOARD', 'Keyboard', 'grey', 'kbd', 'Note priority and bend.', [['PRIORITY', 'LAST, LOW or HIGH note wins.'], ['BEND UP / DOWN, BEND DEST', 'Range; which oscillators.']]),
     S('REVERB', 'Reverb', 'teal', 'reverb', 'Not on the original. Big.', [['ON, SPACE', 'PLATE or CATHEDRAL.'], ['DECAY', 'At full: HOLD. It never ends.'], ['MODULATE, TONE, MIX', 'Shimmer; dark or bright; amount.']])],
    [{'icon': 'hand', 'title': 'Buttons with a value', 'text': 'Click: next value. Shift-click: back.'},
     {'icon': 'save', 'title': 'QUALITY', 'text': 'Top right: ECO to RENDER 8X. HIGH 2X is the default and plenty.'}, ZOOM, SIZE, PHONE],
    [{'icon': 'ear', 'warn': True, 'title': 'MULTIDRIVE + FDBK + RESONANCE', 'text': 'All up: it roars. Your subwoofer will file a complaint.'},
     {'icon': 'clock', 'warn': True, 'title': 'Reverb DECAY at full', 'text': 'HOLD. It stays. Forever. I know how that feels.'}, LOST, SAVEIT],
    [{'summary': 'DUO MODE', 'rows': [['KB CTRL HI', 'OSC 2 plays the higher key'], ['KB CTRL LO', 'OSC 2 plays the lower key'], ['KB CTRL OFF', 'OSC 2 stays as a drone (FREQUENCY ±3 octaves)']]},
     {'summary': 'QUALITY', 'rows': [['ECO 1X', 'Least CPU'], ['HIGH 2X', 'Default'], ['ULTRA 4X, MAX 8X', 'More'], ['RENDER 8X', 'For the final mixdown']]}],
    env='adsr', sec_text='Top: the hardware panel. Bottom (EDIT): what the hardware hides in menus. Click a section\'s name to zoom.',
    disclaimer='KONSEQUENT 73 (formerly KONSEQUENT 37) by swtdr34mz. An independent tribute; Subsequent 37 is a product of Moog Music, who have nothing to do with this plugin.')

# ============================================================================================== MF FRANZBAER ===
M['mf-franzb-r'] = manual('mf-franzb-r', 'MF FRANZBÄR',
    'An analog-style drum computer in the spirit of the MFB Tanzbär: fourteen instruments, toms that turn into congas, a 32-step sequencer with flams, rolls and fills, 12 kits and single outs.',
    'Hi. I\'m <b>P0TI</b>. A dancing bear. I don\'t dance. I don\'t even nod. But the bear does, so let\'s look at the bear.',
    [{'no': 'STEP 1', 'title': 'Load it', 'text': 'Put MF FRANZBÄR on an instrument track. It\'s under the maker <b>swtdr34mz</b>.'},
     {'no': 'STEP 2', 'title': 'Press play', 'text': 'Start your DAW: the sequencer runs with it. Or press <b>Play</b> on the right.', 'img': 'right'},
     {'no': 'STEP 3', 'title': 'Pick a drum, click steps', 'text': 'Click <b>BD1</b> in the button row, then click step buttons at the bottom. Four on the floor. Classic. Like my moods: four, all low.'}],
    [S('LEFT', 'Function keys, left', 'grey', 'left', 'What the step buttons do right now.', [
        ['Rec/ManTrg', 'Record live: what you play lands on the next step.'], ['Acc/Bnd', 'Steps set accents.'],
        ['Sound', 'Steps 3-16 become pads.'], ['Roll/Flame', 'Click a step: flam, roll 2, 3, 4, off.'], ['Fill, A/B', 'One break bar; steps 1-16 or 17-32.'], ['Pattern', 'Steps pick a pattern.']]),
     S('INSTRUMENTS', 'Instrument keys', 'grey', 'instr', 'BD1 to MA: pick a drum and hear it. Its LED blinks on every hit.', [['Click', 'Select and play.'], ['Master', 'Mute mode: instrument keys mute (LED off = muted).']]),
     S('BD1', 'Bass drum 1', 'grey', 'sec0', 'The big one.', [['Attack, Decay', 'Click and length.'], ['Pitch, Tune', 'Drop and note.'], ['Noise, Filter', 'Grit and tone.']]),
     S('BD2', 'Bass drum 2', 'grey', 'sec1', 'The short one.', [['Decay, Tune, Tone', 'Length, note, colour.']]),
     S('SD', 'Snare', 'grey', 'sec2', 'Body and snappy.', [['Tune, D-Tune', 'Pitch of the two heads.'], ['Snappy, S.Decay', 'The rattle and its length.'], ['Tone, Decay', 'Colour and length.']]),
     S('CY, OH, HH, CL', 'Cymbal, hats, clave', 'grey', 'sec3', 'The bright stuff.', [['CY: Decay, Tone', 'Cymbal.'], ['OH, HH: Decay', 'Open and closed hat.'], ['CL: Tune', 'Clave.']]),
     S('CP', 'Clap', 'grey', 'sec7', 'Hands.', [['Decay, Filter, Attack', 'Length, colour, snap.']]),
     S('TOMS', 'Toms (and congas)', 'grey', 'sec8', 'High, mid, low.', [['Tune, Decay', 'Per tom.'], ['The red LED', 'Click it: tom becomes conga (LED on).']]),
     S('RIGHT', 'Function keys, right', 'red', 'right', 'Tempo and play.', [['Data/Tempo', 'Turn for the tempo.'], ['Play', 'Starts its own clock. With the DAW playing, it always follows the DAW.'], ['Shuffle', '7 steps of groove.'], ['Select', 'Pick a drum without playing it.']]),
     S('STEPS', 'The 16 steps', 'yellow', 'steps', 'The beat. Lit = it plays.', [['Click', 'Step on/off for the selected drum.'], ['Shift + step', 'The small labels: step length, copy, clear, MIDI out, setup.']]),
     S('MIXER', 'Mixer', 'blue', 'sec11', 'Pan and level per drum.', [['Knob, fader', 'Pan; loudness.']]),
     S('SOUND · CV3', 'Hidden sounds', 'purple', 'sec12', 'The knobs the real one hides behind CV3.', [['BD:Dist … MA:Dec', 'Kick distortion, snare pitch, tunings, clap count, tom noise, maracas length.']]),
     S('MASTER', 'Master', 'orange', 'sec13', 'Everything together.', [['Accent, Shuffle', 'Accent strength; groove.'], ['Drive, Volume', 'Dirt; loudness.']]),
     S('KIT · PATTERN', 'Kits and banks', 'cyan', 'sec14', 'Sounds and pattern banks.', [['&lt;KIT KIT&gt;, display', 'Step through 12 kits, or click for the list.'], ['SAVE', 'Your kit.'], ['SYNC', 'DAW SYNC, FREE RUN, or TRIGGER (MIDI only).'], ['BANK A-D', 'Four banks of 16 patterns.']])],
    [{'icon': 'split', 'title': 'Single outs', 'text': 'Switch on BD, SD/RS, HH/CY, CP, TO/CO, CB/CL outputs in your DAW: one track per drum.'},
     {'icon': 'drum', 'title': 'MIDI out', 'text': 'Every hit goes out as a General MIDI note on channel 10. Record the pattern as notes.'}, ZOOM, SIZE, PHONE],
    [{'icon': 'fire', 'warn': True, 'title': 'BD:Dist + Drive', 'text': 'The kick gets angry. Very angry.'}, LOST,
     {'icon': 'save', 'title': 'Patterns live in the project', 'text': 'SAVE keeps the kit. The patterns are saved with your DAW project.'}],
    [{'summary': 'Shift + step', 'rows': [['CV1', 'Step length (then tap the last step)'], ['BD1', '16 ↔ 32 steps'], ['BD2 / SD / RS', 'Copy / clear / paste pattern'], ['HH', 'MIDI OUT on/off'], ['MTC', 'Sync mode'], ['MA', 'Quality ECO / HIGH']]},
     {'summary': 'MIDI notes (General MIDI)', 'rows': [['BD1 36, BD2 35', 'Kicks'], ['SD 38/40, RS 37, CP 39', 'Snare, rim, clap'], ['HH 42/44, OH 46, CY 49/51', 'Hats, cymbal'], ['Toms 41-50', 'Low, mid, high'], ['CB 56, CL 75, MA 69/70', 'Cowbell, clave, maracas'], ['Velocity &gt; 110', 'Accent']]}],
    sec_text='Instruments on top, function keys left and right, steps below, the mixer underneath. Click a section\'s name to zoom.',
    env=None, cc74=False, disclaimer='MF FRANZBÄR by swtdr34mz. Its own instrument; not made, endorsed or supported by MFB.')

# ================================================================================================= SÜDPOL 1A ===
M['nique-d0'] = manual('nique-d0', 'SÜDPOL 1A',
    'A virtual-analog lead synth in the spirit of the Nord Lead A1: 47 waveforms, OSC CONFIG, four filter types, MORPH on wheel and velocity, MUTATE, RANDOM and LIKE. 24 voices, 57 programs.',
    'Hi. I\'m <b>P0TI</b>. This one is red. Bright red. Cheerful. I\'m sure it\'s nice. For someone.',
    [{'no': 'STEP 1', 'title': 'Load it', 'text': 'Put SÜDPOL 1A on an instrument track. It\'s under the maker <b>swtdr34mz</b>.'},
     {'no': 'STEP 2', 'title': 'Pick a sound', 'text': 'The arrows next to the program name, or click the name for the list. 57 programs.', 'img': 'top'},
     {'no': 'STEP 3', 'title': 'Turn FREQ', 'text': 'The big red knob. It\'s the filter. Then press <b>MUTATE</b> a few times. Each press: a close cousin of the sound.'}],
    [S('TOP', 'The top bar', 'red', 'top', 'Programs and ideas.', [['STORE', 'Save your own.'], ['LIKE, LIKES', 'Keep the sound as it is now (up to 50). Arrows go back to them.'], ['INIT, MUTATE, RANDOM', 'Plain saw; a near relative; anything.'], ['PANIC', 'All notes off.'], ['OVERSAMPLING, 4:3', 'Quality; a layout for smaller screens.'], ['The long display', 'Touch a control: its name and value.']]),
     S('MORPH', 'Morph', 'green', 'morph', 'One knob move, many knobs move.', [['WHEEL, VELOCITY', 'Pick one, then turn knobs: the green arc shows where the wheel (or a hard key) takes them.'], ['CLEAR', 'Clears that morph.'], ['OCTAVE SHIFT, HOLD', '±2 octaves; hold notes.'], ['PITCH, MOD', 'Bend and mod wheel.']]),
     S('ARPEGGIATOR', 'Arpeggiator', 'yellow', 'arp', 'Hold a chord, it plays the notes.', [['RUN, RATE, MST CLK', 'On; speed; in time with the DAW.'], ['RANGE, DIRECTION', '1-4 octaves; up, down, up/down, random.']]),
     S('VOICE MODE', 'Voice mode', 'grey', 'voice', 'How it plays.', [['MODE', 'Poly, mono, legato.'], ['GLIDE', 'Slide.'], ['UNISON', '1-3: fatter.'], ['BEND RANGE', 'Up to 48 semitones.']]),
     S('LFO', 'LFO', 'purple', 'lfo', 'The wobbler. Its amount is set in OSC and FILTER.', [['RATE/TIME, MST CLK', 'Speed; in time.'], ['SQUARE … S/H', 'Shape.'], ['ENVELOPE', 'Once per note, per voice.']]),
     S('VIBRATO', 'Vibrato', 'purple', 'vib', 'For leads.', [['DLY 1, DLY 2, WHEEL', 'Starts after 0.5 s, 1 s, or with the wheel.'], ['RATE, AMOUNT', 'Speed and depth.']]),
     S('MOD ENV', 'Mod envelope', 'green', 'modenv', 'Moves OSC CTRL and the filter.', [['ATTACK, DECAY, RELEASE', 'Decay at its end holds.'], ['INVERT, VEL', 'Upside down; harder = more.']]),
     S('OSCILLATORS', 'Oscillators', 'blue', 'osc', 'Two endless knobs and one big one.', [['WAVE', '47 waves: classic, organ, bells, digital, e-piano, vowels.'], ['OSC CONFIG', 'What OSC CTRL does: shape, sync, detune, FM, mixes, noise …'], ['OSC CTRL', 'The big knob. The text below says what it does.'], ['LFO AMT, MODENV AMT', 'How much they move OSC CTRL.']]),
     S('FILTER', 'Filter', 'orange', 'filter', 'The big red knob.', [['FREQ, RESONANCE', 'Bright or dark; the whistle.'], ['TYPE', 'LP12, LP24, LP M (ladder), LP TB (diode), BP, HP.'], ['DRIVE, KB TRACK', 'Dirt; high notes brighter.'], ['LFO AMT, MODENV AMT', 'Movement.']]),
     S('AMP ENV', 'Amp envelope', 'green', 'ampenv', 'Volume over time.', [['ATTACK, DECAY, RELEASE', 'Fade in; fall; fade out.'], ['VEL', 'Harder = louder.']]),
     S('FX', 'Effect', 'teal', 'fx', 'One effect at a time.', [['RATE/AMT, ON', 'Speed or amount; on/off.'], ['Type', 'Flanger, phaser, ring mod, chorus, ensemble, drive.']]),
     S('OUTPUT', 'Output', 'grey', 'out', 'The end.', [['LEVEL, PAN', 'Loudness and place.']]),
     S('DELAY', 'Delay', 'teal', 'delay', 'Echoes.', [['TEMPO, MST CLK', 'Time; in time.'], ['FEEDBK 1-4', 'How many repeats.'], ['PING, ANALOG', 'Left-right; echoes bend when you change the time.'], ['DRY/WET, ON', 'Amount; on/off.']]),
     S('REVERB', 'Reverb', 'teal', 'reverb', 'Rooms.', [['DRY/WET, ON', 'Amount; on/off.'], ['Type', 'Room, stage 1/2, hall 1/2.']])],
    [{'icon': 'dice', 'title': 'MUTATE, RANDOM, LIKE', 'text': 'Press MUTATE till you like it. Press LIKE. I wish life had a LIKE button for good moments.'}, ZOOM, SIZE, PHONE],
    [{'icon': 'ear', 'warn': True, 'title': 'DRIVE + RESONANCE + ring mod', 'text': 'Loud and mean. Turn down first.'}, LOST, SAVEIT],
    [{'summary': 'The 47 waves', 'rows': [['PULSE, SAW, TRI, SINE', 'Classic'], ['A1-A7, P1-P3', 'Extended analog; fixed pulse widths'], ['O1-O9', 'Drawbar organs'], ['B1-B5', 'Bells and metal'], ['D1-D8', 'Digital spectra'], ['E1-E4', 'E-pianos, clavinets'], ['F1-F7', 'Vowels']]},
     {'summary': 'OSC CONFIG', 'rows': [['PITCH, DETUNE', 'Tuning of the second part'], ['SHAPE', 'Pulse width, second saw, folding, phase distortion'], ['SYNC', 'Hard sync'], ['MIXES', 'A second wave on a harmonic'], ['FM, AM', 'A sine at 13 ratios'], ['NOISE', 'Hiss']]}],
    sec_text='Left to right like the A1. Click a section\'s name to zoom.',
    env=None, disclaimer='SÜDPOL 1A by swtdr34mz. An independent tribute; Nord Lead A1 is a product of Clavia, who have nothing to do with this plugin.')

# ===================================================================================================== PIPAPO ===
M['pipapo'] = manual('pipapo', 'PIPAPO',
    'An 8 or 16-voice polysynth in the spirit of the Novation Peak: three oscillators with 60 wavetables, overdrive, filter, post drive and distortion, two Animate buttons, a 16-slot mod matrix.',
    'Hi. I\'m <b>P0TI</b>. This one is called PIPAPO. German for "with all the trimmings". Three oscillators, a filter, four effects, the lot. I came with nothing.',
    [{'no': 'STEP 1', 'title': 'Load it', 'text': 'Put PIPAPO on an instrument track (until version 1.4 it was called PEEK). It\'s under the maker <b>swtdr34mz</b>. No keys on the panel: play it from your keyboard or the DAW.'},
     {'no': 'STEP 2', 'title': 'Pick a sound', 'text': 'PATCH <kbd>-</kbd> <kbd>+</kbd>, or the big knob next to the display.', 'img': 'menu'},
     {'no': 'STEP 3', 'title': 'Press ANIMATE', 'text': 'The big buttons 1 and 2, bottom right next to the patch buttons: each patch does something special while you hold them. Animate me. Go on. No? Thought so.'}],
    [S('MASTER', 'Master and Animate', 'grey', 'master', 'Bottom right, next to PATCH.', [['Volume', 'Loudness.'], ['ANIMATE 1, 2', 'Hold: the patch changes in a planned way. HOLD keeps it on.']]),
     S('PATCH', 'Patch', 'grey', 'patch', 'Your sounds.', [['Initialise, Save', 'Start empty; save your own.'], ['Compare, Audition', 'Hear the saved version; hear a demo.'], ['Big knob, - +', 'Step through patches.']]),
     S('MENU', 'Menu and display', 'cyan', 'menu', 'The deep stuff lives here.', [['Osc, Env, LFO, Arp/Clock, Mod, Voice, FX, Settings', 'Open their pages.'], ['Page/Select', 'Next page.'], ['Three buttons left', 'Pick a row.'], ['Big knob, Value - +', 'Change it. Mouse wheel on the display works too.']]),
     S('ARP', 'Arpeggiator', 'yellow', 'arp', 'More in Arp/Clock.', [['Gate', 'Note length.'], ['Key Latch, On', 'Keep playing; on/off.']]),
     S('LFO 1 / 2', 'LFOs', 'purple', 'lfo', 'Two per voice (two more in the menu).', [['Type', 'Shape: triangle, saw, square, S+H.'], ['Fade Time', 'Fades in.'], ['Low, High, Sync, Rate', 'Speed range; in time; speed.']]),
     S('GLIDE', 'Glide', 'grey', 'glide', 'Notes slide.', [['Time, On', 'How long; on/off.']]),
     S('AMP ENVELOPE', 'Amp envelope', 'green', 'ampenv', 'Volume over time.', [['Attack Decay Sustain Release', 'The four sliders. Picture below.']]),
     S('MOD ENVELOPES', 'Mod envelopes', 'green', 'modenv', 'Two more envelopes for movement.', [['Select 1 / 2', 'Which one the sliders set.'], ['A D S R', 'The same four.']]),
     S('OSCILLATORS', 'Three oscillators', 'blue', 'osc', 'Where the sound starts.', [['Range, Coarse, Fine', '16\' to 2\'; tuning.'], ['Wave, more', 'Sine, triangle, saw, square, and 60 wavetables.'], ['Mod Env 2 Depth, LFO 2 Depth', 'Pitch movement.'], ['Shape Amount, Source', 'Fold, pulse width or table position; by hand, Mod Env 1 or LFO 1.']]),
     S('MIXER', 'Mixer', 'blue', 'mixer', 'Who is how loud.', [['Osc 1-3, Noise', 'Levels.'], ['Ring 1*2', 'Ring modulation.'], ['VCA Gain', 'Overall.']]),
     S('FILTER', 'Filter', 'orange', 'filter', 'Bright or dark.', [['Frequency, Resonance', 'Cutoff; the whistle (sings from about 85 %).'], ['Shape, Slope', 'LP, BP, HP; 12 or 24 dB.'], ['Overdrive', 'Dirt before the filter.'], ['Env Depth, Source, LFO 1 Depth', 'Movement.'], ['Osc 3 Filter Mod, Key Tracking', 'Fast wobble; high notes brighter.']]),
     S('EFFECTS', 'Effects', 'teal', 'fx', 'Distortion, chorus, delay, reverb.', [['DISTORTION', 'On the whole sound.'], ['CHORUS', 'Chorus, flanger, phlanger.'], ['DELAY', 'Up to 1.4 s, Sync.'], ['REVERB', 'Time, level, three types.'], ['Bypass', 'All effects off.']]),
     S('BOTTOM', 'Bottom strip', 'grey', 'bottom', 'Settings.', [['VOICES 8 / 16', 'Voice count.'], ['HOST SYNC', 'Follow the DAW.']])],
    [{'icon': 'zoom', 'title': 'Section zoom', 'text': 'Click the little magnifier next to a section name: it fills the window. ESC goes back.'}, SIZE, PHONE],
    [{'icon': 'ear', 'warn': True, 'title': 'Overdrive + Post Drive + Distortion', 'text': 'Three stages of dirt. All up: very loud.'},
     {'icon': 'voices', 'warn': True, 'title': '16 voices', 'text': 'More CPU. QUALITY ECO in Settings helps.'}, LOST, SAVEIT],
    [{'summary': 'MIDI', 'rows': [['CC 1, 11', 'Mod wheel; expression'], ['CC 64', 'Sustain'], ['CC 80 / 81', 'ANIMATE 1 / 2'], ['Pressure', 'Channel and poly']]},
     {'summary': 'Voice modes', 'rows': [['POLY, POLY2', 'Chords'], ['MONO, MONOLG, MONO2', 'One note'], ['UNISON 1-8', 'Fat, with detune and spread']]}],
    env='adsr', sec_text='The sound on top, from the oscillators to the effects. Movement and the menu below.',
    disclaimer='PIPAPO by swtdr34mz (until version 1.4 called PEEK). Unofficial and independent - not affiliated with Novation.')

# =============================================================================================== PILSNER-23 ===
M['pilsner-23'] = manual('pilsner-23', 'PILSNER-23',
    'An organismic, semi-modular drum machine in the spirit of the SOMA Pulsar-23: kick, bass, snare and hats, each with its own looper, a patch field with cables, a shift register and an echo.',
    'Hi. I\'m <b>P0TI</b>. This one is alive, they say. Organismic. Drums that breathe. Good for them. I\'m running on fumes.',
    [{'no': 'STEP 1', 'title': 'Load it', 'text': 'Put PILSNER-23 on an instrument track. It\'s under the maker <b>swtdr34mz</b>.'},
     {'no': 'STEP 2', 'title': 'Pick a preset', 'text': 'The bar at the top: <kbd>◀</kbd> <kbd>▶</kbd> or click the name. Start with FRISCH GEZAPFT.', 'img': 'topbar'},
     {'no': 'STEP 3', 'title': 'Press play, hit pads', 'text': 'Start your DAW. Click the black pads (higher up = harder). Then turn <b>DECAY</b>. Cheers.'}],
    [S('BD', 'Bass drum', 'red', 'sec0', 'Every channel works the same way. The kick:', [['TUNE, PUNCH, CLICK', 'Note; pitch sweep; attack.'], ['DRIVE, FM, FX SEND', 'Dirt; modulation from a cable; to the room and echo.'], ['DECAY, SUSTAIN, CYCLE', 'The shaper. SUSTAIN above zero: never quiet. CYCLE: it hits itself again and again.'], ['LEVEL, LOOP BEATS, REC, CLEAR', 'Loudness; looper length (1-16 beats); record; clear.'], ['Pad', 'Play it. The strip under it shows the loop.']]),
     S('BASS', 'Bass', 'red', 'sec1', 'A synth bass voice.', [['TUNE, WAVE', 'Note; sine to square.'], ['CUTOFF, RESONANCE', 'The filter.']]),
     S('SNARE', 'Snare', 'red', 'sec2', 'Two heads and snares.', [['TUNE, TONE', 'Pitch; heads or snares.'], ['SNAP, RATTLE', 'Snares\' colour and length.']]),
     S('HATS', 'Hats', 'red', 'sec3', 'Metal.', [['TUNE, METAL, COLOR', 'Pitch; noise to six square waves; brightness.'], ['HAT / CYMB', 'Hi-hat or cymbal.']]),
     S('CLOCK', 'Clock', 'red', 'sec4', 'Time.', [['TEMPO, RUN', 'Speed when the DAW is stopped; start.'], ['QUANTIZE', 'OFF, 1/16, 1/32: pulls new hits to a grid.'], ['UNPLUG ALL', 'Pulls every cable.']]),
     S('WIRRWARR', 'Wirrwarr and LFO', 'purple', 'sec5', 'A shift register: a pattern that repeats, and forgets.', [['RATE, BITS', 'Speed; 8 or 16 bits.'], ['CHAOS', 'How often it forgets a bit. Same.'], ['LFO RATE, SHAPE', 'Triangle, square, random.']]),
     S('OUT', 'Out', 'teal', 'sec6', 'Room, echo, dirt.', [['ROOM, ROOM LVL', 'Size; amount.'], ['ECHO TIME, FEEDBACK, ECHO LVL', 'Ping-pong echo; it glides like tape.'], ['DRIVE, VOLUME', 'Dirt; loudness.']]),
     S('PATCH FIELD', 'The patch field', 'cyan', 'field', 'Cables. Drag from a silver OUT to a brass IN.', [['Inputs (brass)', 'TRIG, FM, REC, CUTOFF, COLOR, CLOCK IN.'], ['Outputs (silver)', 'OUT, ENV, LOOP per channel; clock divisions; GATE / CV from Wirrwarr; LFO.'], ['Double-click a post', 'Unplug it. Right-click: its cables, one by one.'], ['REC input', 'Patch Wirrwarr in and it writes the groove for you.']])],
    [{'icon': 'seq', 'title': 'No step grid', 'text': 'Turn REC on and play the pad (or MIDI notes 36-39). Hits stay where you played them. Each loop has its own length: 5 against 4 drifts.'},
     {'icon': 'save', 'title': 'SAVE', 'text': 'Keeps knobs, cables and loops as your own preset.'}, ZOOM, SIZE],
    [{'icon': 'clock', 'warn': True, 'title': 'SUSTAIN up', 'text': 'The channel never stops. A drone. Turn SUSTAIN down to make it stop. If only.'},
     {'icon': 'ear', 'warn': True, 'title': 'FEEDBACK + DRIVE', 'text': 'The echo builds. Watch the level.'}, LOST],
    [{'summary': 'Factory presets', 'rows': [['FRISCH GEZAPFT, SCHAUMKRONE', 'Beats'], ['ORGANISMUS, BROKEN BREAKS', 'Alive, broken'], ['KELLERBIER DRONE, FASS OHNE BODEN', 'Drones'], ['HOPFEN UND MALZ', 'More beats'], ['LEERES GLAS', 'Empty. Start here.']]},
     {'summary': 'MIDI', 'rows': [['36-39', 'BD, BASS, SNARE, HATS'], ['Right-click a knob', 'MIDI learn, automation']]}],
    sec_text='Four channels, the clock, Wirrwarr and OUT on top; the patch field below.',
    env=None, cc74=False, disclaimer='PILSNER-23 by swtdr34mz. Not made, endorsed or supported by SOMA Laboratory.')

# =================================================================================================== T000R! ===
M['t000r'] = manual('t000r', 'T000R!',
    'A ten-channel rhythm machine in the spirit of the Roland TR-1000: ACHT and NEUN circuits after the classic 808 and 909 (four channels with both, layered), the step sequencer with variations, probability, HAT TRICK and OFFSIDE, fills that score goals, effects and a STUDIO view.',
    'Hi. I\'m <b>P0TI</b>. T000R! Like the stadium screams. Nobody ever screamed for a knob. I checked.',
    [{'no': 'STEP 1', 'title': 'Load it', 'text': 'Put T000R! on an instrument track. It\'s under the maker <b>swtdr34mz</b>.'},
     {'no': 'STEP 2', 'title': 'Pick a kit', 'text': 'The bar at the top: <kbd>◀</kbd> <kbd>▶</kbd> or click the name. Start with KICK OFF.', 'img': 'topbar'},
     {'no': 'STEP 3', 'title': 'Press play', 'text': 'Start your DAW (or <b>KICK OFF</b> bottom left). Click a channel key (BD ... RC), then the 16 step keys. That\'s a beat. I made none.'}],
    [S('ACCENT', 'Accent', 'red', 'sec0', 'The loud steps.', [['STEP', 'The step keys show and switch the accent lane.'], ['ACCENT LEVEL', 'How much louder (and punchier) an accent is.']]),
     S('REVERB', 'Reverb', 'teal', 'sec1', 'A room for everyone.', [['REVERB LEVEL, TIME', 'How loud the room is; how long it rings. Each channel sends with C5.']]),
     S('DELAY', 'Delay', 'teal', 'sec2', 'Echoes in time with the beat.', [['DELAY LEVEL', 'How loud the echoes are.'], ['DELAY TIME', '1/16 to 1/2, dotted and triplet too.'], ['FEEDBACK', 'How many come back. Each channel sends with C6.']]),
     S('MASTER FX', 'Master FX', 'purple', 'sec3', 'One effect over the whole mix.', [['ON, TYPE', 'On / off; isolator, crusher, saturator, flanger, phaser or vinyl.'], ['CTRL 1, CTRL 2, CTRL 3', 'The type\'s first knob; its second; its third (the display names them).']]),
     S('ANALOG FX', 'Analog FX', 'orange', 'sec4', 'A filter and dirt, last in line.', [['ON', 'On / off.'], ['FILTER', 'Left: low-pass closes. Right: high-pass opens. Middle: nothing.'], ['DRIVE', 'Dirt.']]),
     S('BD', 'Bass drum', 'red', 'sec5', 'A layer channel: an ACHT and a NEUN kick at once.', [['TUNE, DECAY', 'Pitch; length.'], ['MIX', 'Left the ACHT, right the NEUN, in between both.'], ['ATTACK, TONE, DRIVE', 'The click; brightness and punch; dirt.'], ['LEVEL', 'The fader: its loudness.']]),
     S('SD', 'Snare drum', 'red', 'sec6', 'Layer channel: two snares in one.', [['SNAPPY, TONE, SNAP DEC', 'The snares\' level; the heads\' colour; the snares\' length.']]),
     S('LT', 'Low tom', 'red', 'sec7', 'Layer channel.', [['BEND, NOISE, DRIVE', 'Pitch sweep; a breath of noise; dirt.']]),
     S('HT', 'High tom', 'red', 'sec8', 'Layer channel, higher.', [['BEND, NOISE, DRIVE', 'Pitch sweep; a breath of noise; dirt.']]),
     S('RS', 'Rim shot', 'yellow', 'sec9', 'Single channel: ACHT or NEUN (the ACHT/NEUN key).', [['TUNE, DECAY, TONE', 'Pitch; length; body or click.']]),
     S('HC', 'Hand clap', 'yellow', 'sec10', 'Single channel. The fader cap is gone. Stage life.', [['SPREAD', 'The claps\' spacing and the room after them.']]),
     S('CH', 'Closed hat', 'yellow', 'sec11', 'Six square waves, filtered. It chokes the open hat.', [['TONE', 'Brightness.']]),
     S('OH', 'Open hat', 'yellow', 'sec12', 'The same metal, longer.', [['TONE', 'Brightness.']]),
     S('CC', 'Crash', 'yellow', 'sec13', 'The goal\'s crash, too.', [['TONE', 'Brightness.']]),
     S('RC', 'Ride', 'yellow', 'sec14', 'ACHT: a ping. NEUN: a bell on top.', [['TONE', 'Brightness.']]),
     S('MIXER', 'The mixer', 'teal', 'sec15', 'All ten faders side by side, each channel\'s key under its fader.', [['LEVEL', 'The channel\'s volume (HC\'s cap is gone: stage life).'], ['CHANNEL SELECT', 'Selects the channel for C1-C6 and the step keys (after MUTE: mutes it).']]),
     S('SELECTED CHANNEL', 'The selected channel', 'cyan', 'sec16', 'C1-C6 work on the channel you picked with its key.', [['FILTER CUTOFF, FILTER RESONANCE', 'C1: its low-pass filter; C2: the filter\'s whistle.'], ['COMPRESSOR', 'C3: squash and punch.'], ['PAN, REVERB SEND, DELAY SEND', 'C4: left / right; C5: to the reverb; C6: to the delay.'], ['CHANNEL SELECT', 'Selects the channel (after MUTE: mutes it).'], ['TRACK ◀ ▶', 'The previous / next channel.'], ['ACHT NEUN', 'Single channels: the model. Layer channels: ACHT, both, NEUN.'], ['STUDIO', 'Every channel, every parameter at once.'], ['TAP, TEMPO', 'Tap the tempo or turn it (when the DAW is stopped).'], ['FILL IN', 'A fill in the next bar: STOPPAGE TIME.']]),
     S('STEP SEQUENCER', 'The step keys', 'red', 'sec17', 'The classic way. Pick a channel, tap its steps.', [['STEP REC', 'The keys switch the selected channel\'s steps.'], ['PAD PLAY, PAD REC', 'The keys become drum pads; record what you play into the pattern.'], ['PROB', 'Tap a step: 100, 75, 50, 25 % chance.'], ['HAT TRICK', 'Tap a step: 2, 3 or 4 hits in it.'], ['OFFSIDE', 'Tap a step: early or late. Shift: the other way.'], ['LAST', 'Tap the channel\'s last step. Different lengths drift.'], ['VARIATION', 'A-H: eight variations of the pattern.'], ['CHAIN', 'Then A-H build a row of variations, played in turn.'], ['COPY, PASTE', 'Copies the variation; pastes it over this one.'], ['CLEAR, RANDOM', 'Clears the channel\'s steps; throws them anew.'], ['INIT SOUND', 'The channel\'s knobs back to the start.'], ['SEQUENCER STEP', 'Switches a step (or does what PROB, HAT TRICK, OFFSIDE, LAST say).'], ['OFFSIDE (TIMING)', 'The whole channel early or late (STUDIO).'], ['MUTE', 'Then a channel key mutes it.'], ['KICK OFF, TIME OUT', 'Start, stop (with the DAW stopped).'], ['MORPH, STORE MORPH', 'Keep a sound, then blend into it with the fader.'], ['EVERY', 'A fill every 2, 4, 8, 16 bars. The crash after it: a goal.']])],
    [{'icon': 'seq', 'title': 'Goals', 'text': 'After every fill the crash hits and the scoreboard screams TOOOR!. It counts. Nobody counts my goals.'},
     {'icon': 'knob', 'title': 'STUDIO', 'text': 'Every channel\'s filter, comp, pan, sends, OFFSIDE and mute in one grid. For DAW people.'},
     {'icon': 'cc', 'title': 'Ten outputs', 'text': 'Switch BD Out ... RC Out on in your DAW: that channel leaves the mix.'},
     {'icon': 'cc', 'title': 'CC 74', 'text': 'Moves the analog filter around its knob, not away from it.'}, ZOOM, SIZE, PHONE],
    [{'icon': 'ear', 'warn': True, 'title': 'DRIVE everywhere', 'text': 'BD DRIVE, ANALOG FX DRIVE, SATURATOR: loud adds up. Watch the level.'}, LOST, SAVEIT],
    [{'summary': 'Factory kits', 'rows': [['KICK OFF, DERBY NIGHT, ROUTE ONE', 'Techno, industrial, hardcore'], ['GOLDEN GOAL, OFFSIDE TRAP, CURVA SUD', 'House, garage, italo'], ['NUTMEG, BICYCLE KICK, PENALTY', 'Electro, breaks, EBM'], ['HAT TRICK, LIBERO, TOTAL FOOTBALL', 'Trap, footwork, drum & bass'], ['EXTRA TIME, UNDERDOG, CATENACCIO', 'Minimal, dub, lo-fi'], ['INIT KIT', 'Empty. Start here.']]},
     {'summary': 'MIDI', 'rows': [['36 BD, 38 SD, 41 LT, 45 HT', 'The General MIDI drum notes'], ['37 RS, 39 HC, 42 CH, 46 OH, 49 CC, 51 RC', '...and the rest'], ['CC 74', 'Analog filter'], ['Right-click a knob', 'MIDI learn, automation']]}],
    sec_text='The scoreboard on top, the effects on the left, the line-up and the mixer in the middle, the selected channel on the right, the step keys at the bottom.',
    env=None, cc74=True, disclaimer='T000R! by swtdr34mz. Unofficial and independent: not made, endorsed or supported by Roland.')

# ================================================================================================ HERZRASEN ===
M['herzrasen'] = manual('herzrasen', 'HERZRASEN',
    'A twelve-track drum computer and sampler in the spirit of the Elektron Analog Rytm MKII: 33 analog-style machines on eight voices, a sample layer per track, parameter locks, trig conditions, scenes and performance macros. Plus what Rytm owners keep asking for.',
    'Hi. I\'m <b>P0TI</b>. HERZRASEN. German for a racing heart. Mine doesn\'t race. Mine doesn\'t beat. I\'m a knob.',
    [{'no': 'STEP 1', 'title': 'Load it', 'text': 'Put HERZRASEN on an instrument track. It\'s under the maker <b>swtdr34mz</b>.'},
     {'no': 'STEP 2', 'title': 'Pick a project', 'text': 'The bar at the top: <kbd>◀</kbd> <kbd>▶</kbd> or click the name. Start with HERZSCHLAG.', 'img': 'topbar'},
     {'no': 'STEP 3', 'title': 'Press play', 'text': 'Start your DAW (or the green <b>PLAY</b> key). Click a pad: it plays and becomes the selected track. The step keys show its beat - click them. That\'s it. I\'ll be here, not clicking.'}],
    [S('PADS', 'The twelve pads', 'cyan', 'pads', 'One pad per track: BD SD RS CP, BT LT MT HT, CH OH CY CB. Higher on a pad: louder.', [
        ['PLAY', 'Pads play and select their track. With FUNC: the kit is saved.'], ['MUTE', 'Pads mute tracks.'],
        ['KEYS', 'Pads play the selected track chromatically.'], ['SCENE', 'A held pad: its scene. Hold it and turn an encoder: that knob goes into the scene. FUNC + pad keeps it on.'],
        ['MACRO, QUICK', 'A held pad pushes its macro; drag up for more. Hold it and turn an encoder: that knob goes into the macro. MACRO AMOUNT scales all of them.'],
        ['|| between pads', 'These two share a voice and cut each other. SETUP &gt; VCE SPLIT: they don\'t.']]),
     S('TOP', 'Knobs and modes', 'grey', 'top', 'Along the top.', [
        ['MAIN VOLUME, TRACK LEVEL', 'Everything; the selected track.'], ['MACRO AMOUNT', 'How far the macros push.'],
        ['DAW', 'Off: the sequencer plays with your DAW. Lit: it is quiet, MIDI notes play the pads.'],
        ['Gear', 'SETUP: voices, swing, accent, tempo, pattern change, DAW, separate outs. Twice: SETUP 2 - fixed velocity, click track, live rec quantize, AGE (the circuit\'s age).'],
        ['FX', 'The page keys become SETUP, DELAY, REVERB, DIST, COMP, FX LFO.'], ['Heart', 'Tap the tempo. While the DAW plays, its tempo leads; stopped, HERZRASEN plays at the tapped one. FUNC + Heart: the DAW\'s tempo again.'],
        ['FUNC + MUTE / KEYS / SCENE', 'SOUND (the pool: save, load, clear), TRACK (speed, length), PATTERN (length, pattern change, clear).']]),
     S('DISPLAY', 'The display', 'cyan', 'display', 'Pattern and tempo on top, the page\'s eight values, the track at the bottom.', [
        ['Inverted value', 'A parameter lock on the held step.'], ['GR (COMP page)', 'How hard the compressor squeezes.']]),
     S('ENCODERS', 'Encoders and pages', 'orange', 'encoders', 'Eight encoders A-H. The page keys decide what they do.', [
        ['STEP', 'The track\'s trig defaults, length, speed, machine; on a held step: NOTE VEL LEN, CONDITION, its value, MICRO TIMING, RETRIG, SOUND.'],
        ['SYNTH', 'The machine\'s own knobs.'], ['SAMPLE', 'The sample under the machine. YES here: load your own.'],
        ['FILTER, AMP, LFO', 'Filter and envelope; amp envelope, drive, sends, pan, volume; the LFO.'],
        ['The same key again', 'Its second page: STEP 2 (on a held step), SAMPLE 2 (second sample, sample-rate reduction, slicing), FILTER 2 (a clean HP and LP), LFO 2 (TRK sends it to another track).'],
        ['FUNC + a page key', 'What is printed under it: EUCLID, DELAY, REVERB, DIST, COMP, LFO 2.'],
        ['AMP E and F', 'The track\'s delay and reverb sends. The FX pages only shape the effects.'],
        ['Drag', 'Alt: fine. Ctrl/Cmd: CONTROL ALL - the same knob on all twelve tracks. Double click: default.']]),
     S('LEFT', 'FUNC, TRK, REPEAT', 'grey', 'left', 'The left column.', [
        ['FUNC', 'Second functions: click to latch, or hold Shift.'], ['TRK', 'Pads select without playing.'], ['REPEAT', 'A held pad repeats in 1/16. FUNC + REPEAT: the metronome.']]),
     S('NAV', 'YES, NO and the arrows', 'grey', 'nav', 'Small keys, big jobs.', [
        ['YES', 'Saves the kit. On a held step: the step becomes a sound in the pool. On SAMPLE: load a sample.'],
        ['NO', 'Lets go of the held step. FUNC + NO: the kit as it was saved. Tweak wildly, then this.'],
        ['Arrows', 'On a held step: micro timing and retrig. Otherwise: track and pattern.']]),
     S('PATTERNS', 'Patterns and chains', 'red', 'patterns', '128 patterns: eight banks of 16.', [
        ['A-H', 'A bank. Then a step key picks the pattern.'], ['MODE', 'Sequential, direct start, direct jump, temp jump.'],
        ['FUNC + E-H on a held step', 'Trig mute, accent, swing trig, parameter slide (the values glide to the next trig\'s).']]),
     S('TRANSPORT', 'Rec, play, stop', 'green', 'transport', 'And the chain.', [
        ['REC', 'While it plays: pads you hit are recorded. Stopped: grid recording. REC, then STOP: step recording.'],
        ['STOP twice', 'Every sound and every effect tail off at once.'], ['FUNC + REC / PLAY / STOP', 'COPY / CLEAR / PASTE: the held step, the track, or the pattern (after A-H).'],
        ['Chain key', 'Then patterns in turn, then the key again.'], ['Broom key', 'Clears the chain.'], ['FILL', 'Held: fills. FUNC + FILL keeps it on.']]),
     S('STEPS', 'The step keys', 'purple', 'steps', 'Sixteen at a time; PAGE for the next sixteen.', [
        ['Click', 'A trig on or off.'], ['Right click, long press', 'The step is held: every encoder now writes a lock for it. A dot: the step has locks.'],
        ['FUNC + click', 'A trigless lock: it changes the sound that plays, starts nothing.'], ['FUNC + PAGE', 'The track\'s length: 16, 32, 48, 64.']])],
    [{'icon': 'knob', 'title': 'EDIT', 'text': 'EDIT in the top bar: one track\'s whole sound on one screen in an LCD look. SYNTH, SAMPLE, FILTER, AMP, EXTRA, both LFOs and every effect as knobs; right click a step on top and the knobs write its locks.'}, {'icon': 'seq', 'title': 'STUDIO', 'text': 'The button in the top bar: all twelve tracks at once with velocity, micro timing, conditions, locks drawn as lanes, a step inspector, selections, pattern tiles, variants A-D, grooves (also from a dropped MIDI file), big pads, the history. The hardware hides things. This doesn\'t. Neither do I. Nothing to hide.'},
     {'icon': 'knob', 'title': 'KIT MORPH, MUTATE', 'text': 'In STUDIO: STORE B, turn on to another kit, fade between the two. MUTATE varies a track a little. Ctrl/Cmd+Z if a little was too much.'},
     {'icon': 'voices', 'title': 'The analog part', 'text': 'Every voice its own parts, drifting, warming up; the VCA saturating, the supply sagging, hiss. AGE in SETUP 2 sets how much. BD and XT T-BRIDGE: the classic struck resonator.'},
     {'icon': 'cc', 'title': 'Keyboard and controller', 'text': 'Z X C V / A S D F / Q W E R are the pads, SPACE plays. CC 16-23 turn encoders A-H on any page. Drag MIDI out of the top bar, drop a WAV on a pad.'},
     {'icon': 'seq', 'title': 'New trig conditions', 'text': 'FIL% (a chance only in fills), &gt;=N (from loop N on), &lt;N (only before it). Build a track up, let it fade. The hardware doesn\'t. I don\'t either. I just sit here.'},
     {'icon': 'knob', 'title': 'Two LFOs, one more filter', 'text': 'LFO 2 can move another track - or LFO 1. FILTER 2 keeps the low end of a sample out of the kick\'s way.'},
     {'icon': 'cc', 'title': 'Eight outputs', 'text': 'One stereo pair per voice, like the back of the hardware. SEP in SETUP takes them out of the main mix.'},
     {'icon': 'cc', 'title': 'CC 74', 'text': 'Moves every filter around its knob.'}, SIZE],
    [{'icon': 'ear', 'warn': True, 'title': 'Delay feedback up, overdrive up', 'text': 'It gets loud before it gets ugly. A limiter is in there. Your ears aren\'t replaceable. Mine were never installed.'}, LOST, SAVEIT],
    [{'summary': 'Factory projects', 'rows': [['INIT', 'The classic kit, nothing programmed'], ['HERZSCHLAG', 'A groove: locks, conditions, the bass tom as a bassline'], ['KAMMERFLIMMERN', 'Fast and broken: euclid, retrig rolls'], ['STOLPERHERZ', 'Split voices, LFO 2 across tracks, a sliced sample']]},
     {'summary': 'MIDI', 'rows': [['36 BD, 38 SD, 37 RS, 39 CP, 41 BT', 'General MIDI drum notes'], ['43 LT, 45 MT, 50 HT, 42 CH, 46 OH, 49 CY, 56 CB', '...and the rest'], ['60 and up', 'The selected track, chromatic'], ['CC 74', 'Every filter'], ['Right-click an encoder', 'MIDI learn, automation']]}],
    sec_text='The pads on the left, the display and encoders on the right, the step keys along the bottom. Like the hardware, minus the weight.',
    sec_say='No section zoom here: the panel is one big instrument. Drag the window bigger. I would, if I had hands.',
    env=None, cc74=True, disclaimer='HERZRASEN by swtdr34mz. Unofficial and independent: not made, endorsed or supported by Elektron. Analog Rytm is a trademark of Elektron.')

# =============================================================================================== PROBLEM 12 ===
M['problem-12'] = manual('problem-12', 'PROBLEM 12',
    'A 12-voice bi-timbral hybrid polysynth in the spirit of the Sequential Prophet 12, on a panel of its own: four oscillators with wavetables, CHARACTER, feedback, two filters, four delays per voice. Split or stack.',
    'Hi. I\'m <b>P0TI</b>. PROBLEM 12. Twelve problems. I have more, but they don\'t make a synth out of mine.',
    [{'no': 'STEP 1', 'title': 'Load it', 'text': 'Put PROBLEM 12 on an instrument track. It\'s under the maker <b>swtdr34mz</b>. No keys: play it from your keyboard or the DAW.'},
     {'no': 'STEP 2', 'title': 'Pick a sound', 'text': '<b>Program -</b> / <b>Program +</b> under the display, or click the program name in the display for the list.', 'img': 'program'},
     {'no': 'STEP 3', 'title': 'Turn Frequency', 'text': 'The big knob in LOW-PASS FILTER. Then Girth and Drive in CHARACTER. Every control has its own knob or fader. No menus. I approve.'}],
    [S('PROGRAM', 'Display and programs', 'cyan', 'program', 'The middle. Shows the program and what you touched last.', [['Display', 'The program; the last control and its value. Click the name for the list.'], ['Program - / +', 'The previous / next sound.'], ['Edit Layer B, Split A|B, Stack A+B', 'Edit B; low keys A, high keys B; both on every key.'], ['12 Voices, High Quality', '6 or 12 voices; double rate (more CPU) or ECO.'], ['Write, Compare, Copy A > B', 'Save your own; hear the saved version; copy layer A to B.']]),
     S('MASTER', 'Master', 'grey', 'master', 'Top left.', [['Volume, Distortion, Layer Vol', 'Loudness; dirt per layer; the layer\'s level.'], ['Split Point', 'Where Split A|B divides the keys.'], ['Transpose, Uni Detune', 'Octaves; how far unison voices spread.'], ['Bend Up, Bend Down', 'Pitch bend ranges.'], ['Unison, Glide, Hold, Panic', 'All voices on one note; slide; notes keep playing; everything off.']]),
     S('ARPEGGIATOR', 'Arpeggiator', 'yellow', 'arp', 'Hold a chord, it plays the notes.', [['Mode, Range, Repeats', 'Up, down, up+down, assign, random; 1-3 octaves; each note 1-4 times.'], ['Divide, BPM, Tap Tempo', 'Note value; speed; click the beat.'], ['Arpeggiator, Latch', 'On / off; keeps playing when you let go.']]),
     S('LFO', 'LFO 1-4', 'purple', 'lfo', 'Buttons 1-4 pick which LFO the knobs show. The LEDs move with them.', [['Frequency, Amount', 'Speed; how much.'], ['Shape, Destination', 'Eight shapes; where to.'], ['Phase, Slew', 'Where it starts; rounded corners.'], ['Sync, Key Sync', 'In time; restart with each note.']]),
     S('MODULATION', 'Mod slots', 'purple', 'mod', 'Sixteen slots. The LEDs: the one shown, and the ones in use.', [['Slot', 'Turn to pick slot 1-16.'], ['Source, Destination', '27 sources, 98 destinations. Click the knob for the list.'], ['Amount', 'How much, plus or minus.']]),
     S('ENVELOPES 3 + 4', 'Envelopes 3 and 4', 'green', 'env34', 'Two more envelopes for anything.', [['Envelope 3, Envelope 4', 'Pick which one.'], ['Destination, Amount, Velocity', 'Where; how much; harder = more.'], ['Delay ... Release', 'The shape, on faders.'], ['Repeat', 'Loops it: a slow LFO with a shape.']]),
     S('OSCILLATORS', 'Oscillators 1-4', 'blue', 'osc', 'All four at once, one row each.', [['Shape', 'Saw, pulse, triangle, sine, 12 wavetables, noise.'], ['Wave L, Wave R', 'With a wavetable: what Shape Mod morphs to, left and right.'], ['Pitch, Fine, Shape Mod, Level', 'Tuning; the wave\'s shape; loudness.'], ['FM, AM', 'The next oscillator bends this one: bells, metal.'], ['Glide, Sync, Key', 'Slide; hard sync; follow the keys.'], ['Sub Octave, Slop, FM Mode', 'A sine below osc 1; analog drift; exponential or linear FM.'], ['Glide Mode, Key Assign, Unison Mode', 'How glide and unison behave.']]),
     S('CHARACTER', 'Character', 'orange', 'char', 'Colour before the filter.', [['Girth, Air', 'Low thickness; high sheen.'], ['Hack, Decimation', 'Fewer bits; lower sample rate. Crunch.'], ['Drive', 'Tape-style saturation.']]),
     S('LOW-PASS FILTER', 'Low-pass filter', 'orange', 'lpf', 'Bright or dark.', [['Frequency, Resonance, Key Amount', 'Brightness; whistle; higher notes brighter.'], ['4 Pole', 'Steep (on) or soft.'], ['Env Amount, Velocity', 'How much the envelope opens it; harder = more.'], ['Delay ... Release, Repeat', 'Its envelope, on faders; loop it.']]),
     S('HIGH-PASS', 'High-pass filter', 'orange', 'hpf', 'Takes away the bass.', [['Frequency, Resonance, Key Amount', 'Same idea, from below.']]),
     S('AMPLIFIER', 'Amplifier', 'green', 'amp', 'Volume over time.', [['Env Amount, Velocity', 'How much the envelope opens it; harder = louder.'], ['Pan Spread, Volume', 'Voices across stereo; the program\'s level.'], ['Delay ... Release, Repeat', 'Its envelope, on faders; loop it.']]),
     S('FEEDBACK', 'Feedback', 'red', 'fb', 'The voice back into itself, tuned to the key.', [['Amount', 'Minus or plus. At the ends it howls.'], ['Tuning', 'The loop\'s pitch: strings, combs.']]),
     S('DELAY', 'Delays 1-4', 'teal', 'delay', 'Four delays in every voice, one row each.', [['Time, Amount, Feedback', 'How long; how loud; how many echoes.'], ['Filter, HP', 'Darker echoes (or thinner with HP on).'], ['Pan, Sync', 'Where in stereo; in time with the DAW.']])],
    [{'icon': 'syx', 'title': 'Prophet 12 SysEx', 'text': 'WRITE &gt; Import... loads Prophet 12 .syx files (programs, banks, all banks). Export .syx sends one back.'},
     {'icon': 'cc', 'title': 'CC 74', 'text': 'Moves the cutoff around the knob, not away from it.'}, ZOOM, SIZE, PHONE],
    [{'icon': 'ear', 'warn': True, 'title': 'FEEDBACK at \u00b1127', 'text': 'It howls. On purpose. Turn down first.'},
     {'icon': 'voices', 'warn': True, 'title': '12 voices, High Quality', 'text': 'Heavy on the CPU. 6 voices or ECO helps.'}, LOST, SAVEIT],
    [{'summary': 'The 12 wavetables', 'rows': [['Tines, Mellow, Church, Muted', 'Soft'], ['Nasal, Boing, Gothic, Ahhh', 'Middle'], ['Shrill, Ohhhh, Buzzzz, Meh', 'Bright. "Meh" is my favourite.']]},
     {'summary': 'MIDI', 'rows': [['CC 1, 2, 4, 11', 'Mod wheel, breath, foot, expression'], ['CC 16-19', 'Touch sliders'], ['CC 64', 'Sustain'], ['CC 74', 'Cutoff around the knob']]}],
    env='adsr', sec_text='One panel: the program in the middle, modulation on top, the sound\'s path left to right below.',
    disclaimer='PROBLEM 12 by swtdr34mz. Unofficial and independent: not made, endorsed or supported by Sequential. Prophet is a trademark of Sequential.')

# ================================================================================================ PROBLEM 6 ===
M['problem-6-vst'] = manual('problem-6-vst', 'PROBLEM 6',
    'A seven-voice analog-style polysynth in the spirit of the Sequential Prophet-6: Poly Mod, Vintage, Voice Spread, two filters and big reverbs with shimmer. The same engine as the FM-1 mod.',
    'Hi. I\'m <b>P0TI</b>. PROBLEM 6. The first one. Everyone remembers their first. I don\'t. I was a knob even then.',
    [{'no': 'STEP 1', 'title': 'Load it', 'text': 'Put PROBLEM 6 on an instrument track. It\'s under the maker <b>swtdr34mz</b>.'},
     {'no': 'STEP 2', 'title': 'Pick a sound', 'text': 'The white keys 0-9 and TENS SELECT, or PREV / NEXT under the name.', 'img': 'bottom'},
     {'no': 'STEP 3', 'title': 'Turn CUTOFF', 'text': 'The big knob in LOW-PASS FILTER. Then VINTAGE, all the way up. Old, wobbly, charming. Two out of three for me.'}],
    [S('EFFECTS', 'Effects', 'teal', 'sec0', 'Like on the Prophet-6: SELECT an effect, its knobs appear.', [['SELECT', 'Chorus, Reverb, Space, Delay, Dly Mod.'], ['MIX, RATE, DEPTH', 'Change with the effect. The red displays show what and how much.'], ['MASTER VOL', 'Loudness.']]),
     S('ARPEGGIATOR', 'Arpeggiator', 'yellow', 'sec1', 'Hold a chord, it plays the notes.', [['ON/OFF', 'On / off.'], ['VALUE, OCTAVES, MODE, GATE', 'Note length; 1-4 octaves; up, down, random, played; length.']]),
     S('SLOP &amp; VOICE SPREAD', 'Slop and spread', 'grey', 'sec2', 'The secret sauce.', [['SLOP', 'Each voice a bit off: drift, like an old synth.'], ['VOICE SPREAD', 'Voices spread in stereo.']]),
     S('DISTORT', 'Distortion', 'red', 'sec3', 'Dirt.', [['AMOUNT', 'How much.']]),
     S('POLY MOD', 'Poly Mod', 'purple', 'sec4', 'Osc 2 and the filter envelope move other things. Metal, bells, sweeps.', [['FILTER ENV, OSC 2', 'How much from each.'], ['FREQ 1, SHAPE 1, PW 1, FILTER', 'What they move.']]),
     S('LFO 1 / 2', 'Two LFOs', 'purple', 'sec5', 'Wobble.', [['FREQUENCY, SYNC', 'Speed; in time.'], ['Shape', 'Triangle, saw, ramp, square, random.'], ['INITIAL AMT, destination', 'How much; where to.'], ['RETRIG', 'Restart with each note.']]),
     S('AFTERTOUCH', 'Aftertouch', 'pink', 'sec7', 'Push the keys down: something happens.', [['AMOUNT, CURVE, SMOOTH', 'How much, how it responds.'], ['DEST', 'Filter, swell, vibrato, pitch, poly mod …']]),
     S('OSCILLATOR 1', 'Oscillator 1', 'blue', 'sec8', 'Where the sound starts.', [['FREQUENCY', 'Pitch.'], ['SHAPE', 'Triangle to saw to square, smoothly.'], ['PULSE WIDTH, SYNC', 'Width; synced to osc 2.']]),
     S('OSCILLATOR 2', 'Oscillator 2', 'blue', 'sec9', 'The second one.', [['FREQUENCY, FINE', 'Pitch; detune.'], ['SHAPE, PULSE WIDTH', 'Wave.'], ['LOW FREQ, KEYBOARD', 'Use it as an LFO; follow the keys or not.']]),
     S('LOW SPLIT', 'Low split', 'yellow', 'sec10', 'The left hand plays something else.', [['SPLIT', 'Off, or the left hand 1-3 octaves down.'], ['POINT', 'Where the split is.'], ['LOW HOLD', 'Keeps the left hand\'s chord.']]),
     S('MIXER', 'Mixer', 'blue', 'sec12', 'Who is how loud.', [['OSC 1, OSC 2, SUB OCTAVE, NOISE', 'Levels.']]),
     S('LOW-PASS', 'Low-pass filter', 'orange', 'sec13', 'Bright or dark.', [['CUTOFF, RESONANCE', 'Brightness; the whistle.'], ['ENV AMOUNT, VELOCITY, KEYBOARD', 'Envelope; harder = brighter; high notes brighter.']]),
     S('HIGH-PASS', 'High-pass filter', 'orange', 'sec14', 'Takes away bass.', [['CUTOFF, RESONANCE', 'Same idea, from below.'], ['ENV AMOUNT, VELOCITY, KEYBOARD', 'As above.']]),
     S('ENVELOPES', 'Filter and amp envelopes', 'green', 'sec11', 'How a note starts and ends.', [['ATTACK DECAY SUSTAIN RELEASE', 'The usual four. Picture below.'], ['VELOCITY', 'Harder = more.']]),
     S('BOTTOM', 'Programs and playing', 'grey', 'bottom', 'The bottom row.', [['HOLD, GLIDE AMT, UNISON, BEND RANGE', 'Hold notes; slide; all voices on one note; bend.'], ['PROGRAM, TENS SELECT, 0-9', 'Pick a program.'], ['INIT, WRITE', 'Start empty; save your own.'], ['PROGRAM NAME, PREV, NEXT', 'The name; step through.']])],
    [{'icon': 'mpc', 'title': 'Same as the FM-1', 'text': 'The same engine as the FM-1 mod: a patch sounds the same on both.'}, ZOOM, SIZE, PHONE],
    [{'icon': 'ear', 'warn': True, 'title': 'Space + shimmer + swell', 'text': 'Huge. Endless. Turn the MIX down before it eats the mix.'}, LOST, SAVEIT],
    [{'summary': 'Effects', 'rows': [['Chorus', 'Width'], ['Reverb', 'Room, hall, plate, spring'], ['Space', 'Shimmer and swell'], ['Delay, Dly Mod', 'Echoes; modulated echoes']]},
     {'summary': 'MIDI', 'rows': [['CC 1', 'Mod wheel (more LFO 1)'], ['CC 64', 'Sustain'], ['CC 74', 'Cutoff'], ['Aftertouch', 'Poly and channel']]}],
    env='adsr', sec_text='Laid out like the Prophet-6. Click a section\'s name to zoom.',
    disclaimer='PROBLEM 6 by swtdr34mz. An independent tribute; Prophet-6 is a product of Sequential, who have nothing to do with this plugin.')

# =================================================================================================== REEVES ===
M['reeves'] = manual('reeves', 'REEVES',
    'A 16 or 8-voice bi-timbral polysynth in the spirit of the Sequential Prophet Rev2: shape-morphing DCOs, a Curtis-style filter, four LFOs, an effect per layer. Loads Rev2 SysEx.',
    'Hi. I\'m <b>P0TI</b>. Sixteen voices. Two layers. And here I am, a single knob in a single layer. Fine. Let\'s go.',
    [{'no': 'STEP 1', 'title': 'Load it', 'text': 'Put REEVES on an instrument track. It\'s under the maker <b>swtdr34mz</b>. No keys: play it from your keyboard or the DAW.'},
     {'no': 'STEP 2', 'title': 'Pick a sound', 'text': 'Turn <b>PROGRAM</b> and <b>BANK</b> next to the display, or click the display for the list.', 'img': 'top'},
     {'no': 'STEP 3', 'title': 'Turn CUTOFF', 'text': 'First knob in LOW-PASS FILTER. Then SHAPE MOD on the oscillators. Warm. Warmer than me.'}],
    [S('TOP', 'The top row', 'grey', 'top', 'Programs, modulation, voice.', [
        ['MASTER VOLUME', 'Loudness.'], ['ASSIGN SRC / DEST, SELECT, AMOUNT', 'Mod matrix: 8 slots, pick source and target.'], ['RATE/TIME, GLIDE', 'Glide speed; on/off.'],
        ['UNISON, HOLD', 'All voices on one note; hold.'], ['PARAMETER, VALUE', 'The display\'s line and its value.'], ['PROGRAM, BANK', 'Pick a sound.'],
        ['Write, Compare, Global', 'Save; hear the saved version; settings.'], ['Split A|B, Stack A+B, Edit Layer B', 'Two sounds: split or stacked.'], ['VOICES, HOST SYNC', '8 or 16; follow the DAW.']]),
     S('LFO', 'Four LFOs', 'purple', 'lfo', 'Buttons 1-4 pick which LFO the knobs show.', [['SHAPE', 'Triangle, saw, reverse saw, square, random.'], ['FREQUENCY, CLK SYNC', 'Speed; in time.'], ['DESTINATION, AMOUNT', 'Where to; how much.'], ['KEY SYNC', 'Restart with each note.']]),
     S('CLOCK', 'Clock', 'red', 'clock', 'Tempo for the arp and synced things.', [['BPM, DIVIDE', 'Speed; note value.'], ['TAP TEMPO', 'Click the beat.']]),
     S('ARP', 'Arp', 'yellow', 'arp', 'Hold a chord, it plays the notes.', [['MODE', 'Up, down, up+down, random, assign.'], ['ON/OFF', 'On / off.']]),
     S('LOW SPLIT', 'Low split', 'yellow', 'split', 'The left hand plays lower.', [['SPLIT', 'Off, -1, -2, -3 octaves.'], ['POINT', 'Where.'], ['LOW HOLD', 'Keeps the left hand\'s notes.']]),
     S('EFFECT', 'Effect', 'teal', 'fx', 'One effect per layer.', [['ON/OFF, SELECT', 'Pick: delays, chorus, phasers, flangers, reverb, ring mod, distortion, HP filter.'], ['MIX, PARAM 1, PARAM 2', 'Amount; the two settings.'], ['CLK SYNC', 'Delay in time.']]),
     S('AUX ENVELOPE', 'Auxiliary envelope', 'green', 'aux', 'A third envelope for anything.', [['DESTINATION, ENV AMOUNT, VELOCITY', 'Where; how much; harder = more.'], ['DELAY, ATTACK, DECAY, SUSTAIN, RELEASE', 'The shape.']]),
     S('OSCILLATORS', 'Oscillators', 'blue', 'osc', 'Two of them.', [['OSC FREQ, FINE TUNE', 'Pitch.'], ['SHAPE, SHAPE MOD', 'Saw, saw+tri, triangle, pulse; and the morph.'], ['SUB OCTAVE, NOISE, OSC MIX', 'Low end; hiss; balance.'], ['SYNC, OSC SLOP', 'Hard sync; analog drift.']]),
     S('LOW-PASS', 'Low-pass filter', 'orange', 'lpf', 'Curtis-style, like the Rev2.', [['CUTOFF, RESONANCE', 'Brightness; whistle.'], ['ENV AMOUNT, VELOCITY, KEY AMOUNT', 'Movement.'], ['AUDIO MOD', 'Osc 1 wobbles the filter fast: grit.'], ['4 POLE', 'Steep or soft.'], ['DELAY … RELEASE', 'The filter envelope.']]),
     S('AMPLIFIER', 'Amplifier', 'green', 'amp', 'Volume over time.', [['PAN SPREAD', 'Voices across stereo.'], ['ENV AMOUNT, VELOCITY', 'How much; harder = louder.'], ['DELAY … RELEASE', 'The volume envelope.']])],
    [{'icon': 'syx', 'title': 'Rev2 SysEx', 'text': 'Click the display: Import Rev2 SysEx file. Your Rev2\'s programs become yours here.'}, ZOOM, SIZE, PHONE],
    [{'icon': 'ear', 'warn': True, 'title': 'UNISON 16', 'text': 'Sixteen voices on one note. Massive. And a lot of CPU.'}, LOST, SAVEIT],
    [{'summary': 'Effects', 'rows': [['Delays', 'Delay Mono, DDL Stereo, BBD Delay'], ['Movement', 'Chorus, Phaser High / Low / Mst, Flanger 1 / 2'], ['Other', 'Reverb, Ring Mod, Distortion, HP Filter']]},
     {'summary': 'Layers', 'rows': [['SINGLE', 'All voices to A'], ['STACK A+B', 'Both sounds on every key'], ['SPLIT A|B', 'Low keys A, high keys B (point in MISC PARAMS)']]}],
    env='adsr', sec_text='The Rev2 desktop module. Click a section\'s name to zoom.',
    disclaimer='REEVES by swtdr34mz. An independent tribute; Prophet Rev2 is a product of Sequential, who have nothing to do with this plugin. No Sequential sounds included.')

# ============================================================================================== SCHALL&RAUM ===
M['schall-raum'] = manual('schall-raum', 'SCHALL&RAUM',
    'A stereo reverb with a fixed chain: pre filter, room with shimmer and hold, post filter, harmonics that add overtones, a compressor and the output. Every part automatable.',
    'Hi. I\'m <b>P0TI</b>. This one is an effect, a reverb. It makes everything sound like it\'s in a big empty hall. Lonely. Echoing. Feels like home.',
    [{'no': 'STEP 1', 'title': 'Load it', 'text': 'Put SCHALL&amp;RAUM on an <b>effect slot</b> (insert or send) in your DAW. It\'s under the maker <b>swtdr34mz</b>.'},
     {'no': 'STEP 2', 'title': 'Pick a preset', 'text': 'PREV / NEXT, or click the display for the list: Rooms, Shimmer, Hold, Harmonics, Compressed.', 'img': 'presets'},
     {'no': 'STEP 3', 'title': 'Turn MIX', 'text': 'Top right. Left = dry, right = all hall. On a send track, leave it at full.'}],
    [S('PRE FILTER', 'Pre filter', 'cyan', 'sec0', 'Before the hall. The sound flows left to right.', [['LOW CUT, HIGH CUT', 'No bass mud in the room; less hiss.'], ['PREDELAY', 'A gap before the hall (0-500 ms). Keeps vocals clear.']]),
     S('ROOM', 'Room', 'cyan', 'sec1', 'The hall itself.', [['ROOM, DECAY', 'Size; how long (0.2-40 s).'], ['DAMPING', 'How fast the highs fade.'], ['MODULATION', 'The hall floats a little.'], ['SHIMMER, SHIMMER PITCH', 'Each round the tail shifts up (or down): it climbs and climbs. Like my to-do list.']]),
     S('POST FILTER', 'Post filter', 'cyan', 'sec2', 'After the hall.', [['LOW CUT, HIGH CUT', 'Shape the tail. MIDI CC 74 moves HIGH CUT around its knob.']]),
     S('HARMONICS', 'Harmonics', 'purple', 'sec3', 'Adds overtones instead of cutting frequencies.', [['HARMONICS', 'How much.'], ['FOCUS', 'Where: 60 Hz to 8 kHz.'], ['COLOR', 'Warm (even) or bright (odd) overtones.'], ['RING', 'A comb on FOCUS rings along.'], ['OVERTONES', 'The LED lights with what\'s added.']]),
     S('COMPRESSOR', 'Compressor', 'orange', 'sec4', 'Squeezes the tail.', [['COMPRESSION', 'More = lower threshold, higher ratio; level stays even.'], ['SPEED', 'Slow or fast.'], ['GAIN REDUCTION', 'The LEDs show how much it squeezes.']]),
     S('OUTPUT', 'Output', 'green', 'sec5', 'The end.', [['MIX', 'Dry or wet.'], ['OUTPUT', '-24 to +12 dB.'], ['WIDTH', 'Mono to wide (only the hall).']]),
     S('FOOTSWITCHES', 'The two footswitches', 'yellow', 'foot', 'Like a guitar pedal.', [['ON', 'On / off. Off: the tail still rings out. Nice touch.'], ['HOLD', 'Freezes the room: nothing new in, nothing fades. LED on.']])],
    [{'icon': 'hand', 'title': 'Everything automates', 'text': 'Every knob and both footswitches. Right-click: MIDI learn.'},
     {'icon': 'save', 'title': 'Presets', 'text': 'SAVE keeps your own. A preset leaves HOLD and ON as they are.'}, ZOOM, SIZE],
    [{'icon': 'ear', 'warn': True, 'title': 'SHIMMER + long DECAY', 'text': 'It climbs into dog-whistle land. HIGH CUT helps.'},
     {'icon': 'clock', 'warn': True, 'title': 'HOLD', 'text': 'Frozen forever, until you press it again. I\'ve been on HOLD for years.'}, LOST],
    [{'summary': 'The chain', 'rows': [['1', 'PRE FILTER'], ['2', 'ROOM (with SHIMMER and HOLD)'], ['3', 'POST FILTER'], ['4', 'HARMONICS'], ['5', 'COMPRESSOR'], ['6', 'OUTPUT']]}],
    sec_text='The chain, left to right, like the arrows on the panel.',
    env=None, disclaimer='SCHALL&amp;RAUM by swtdr34mz. Built on an idea from a user of the plugins.')

# =================================================================================================== STR34M1X ===
M['str34m1x'] = manual('str34m1x', 'STR34M1X',
    'Your mix bus, live on your phone. Scan the QR code, same WiFi, no app: the phone plays the mix as you mix. Car check, what Spotify and TikTok do to your loudness, a reference track, notes from the couch.',
    'Hi. I\'m <b>P0TI</b>. Most people will hear your song on a phone. Through one tiny speaker. Next to a fridge. This plugin lets you suffer that in real time.',
    [{'no': 'STEP 1', 'title': 'Load it', 'text': 'Put STR34M1X <b>last on the mix bus</b> (master). It\'s under the maker <b>swtdr34mz</b>.'},
     {'no': 'STEP 2', 'title': 'Scan the code', 'text': 'Phone on the <b>same WiFi</b> as the computer, camera on the QR code, open the link.', 'img': 'sec0'},
     {'no': 'STEP 3', 'title': 'Tap TO LISTEN', 'text': 'Play your song. The phone plays along, about a tenth of a second late. iPhone: silent switch off.'}],
    [S('PHONE', 'Phone', 'orange', 'sec0', 'The way in.', [['QR CODE', 'Scan it with the phone\'s camera (same WiFi): the phone plays the mix live.'], ['LIVE', 'Lit while at least one phone listens. Several can.'], ['NET', 'Next network address, if the computer has more than one (WiFi and LAN).'], ['COPY', 'Copies the address, to type it in by hand.']]),
     S('LOUDNESS', 'Loudness', 'yellow', 'sec1', 'The needle: short-term loudness against the platform\'s target. 0 = target.', [['READOUT', 'ST short-term, INT integrated (since play), PK peak, and what the platform does to it.'], ['RESET', 'Starts the integrated loudness again (it also restarts on every play).']]),
     S('TRANSLATION', 'Translation', 'red', 'sec2', 'What the phone throws away.', [['BASS LOST', 'How much of the mix lies below what a phone speaker can play.'], ['MONO LOSS', 'How much of the mix vanishes when left and right are summed.']]),
     S('LISTEN', 'Listen', 'blue', 'sec3', 'What you hear, on the monitors and the phone.', [['SOURCE', 'MIX: your mix. REF: the reference track, on the monitors and the phone.'], ['MONO', 'MONO sums left and right, like one phone speaker.'], ['PLAYS ON', 'What the platform\'s normalisation does: turned down to its target (Apple also up). TikTok and Instagram also lose the top.'], ['SPEAKER SIM', 'A rough phone, laptop, earbuds or car on your monitors. The phone never gets it.']]),
     S('REFERENCE', 'Reference', 'green', 'sec4', 'A song you like, for comparing.', [['LOAD', 'Load a reference track (WAV, AIFF, FLAC, MP3, OGG).'], ['FROM TOP', 'The reference from its start.'], ['MATCH', 'The reference at your mix\'s loudness, so you compare the sound, not the volume.'], ['TRIM', 'The reference up or down by hand (-12 to +12 dB), on top of MATCH.']]),
     S('NOTES', 'Notes from the phone', 'purple', 'sec5', 'Ideas from the couch.', [['NOTES', 'What you tapped on the phone, at the song position it happened.'], ['COPY, CLEAR', 'The notes as text; gone.']])],
    [{'icon': 'phone', 'title': 'Car check', 'text': 'Connect the phone to the car\'s Bluetooth first, then scan. Your mix in the car while you mix. Bring a laptop and a long cable. Or a very big WiFi.'},
     {'icon': 'hand', 'title': 'Everything automates', 'text': 'Every knob and switch. Right-click: MIDI learn.'}, ZOOM, SIZE],
    [{'icon': 'ear', 'warn': True, 'title': 'No sound on the iPhone?', 'text': 'The silent switch. It mutes web audio. And turn off auto-lock while you listen.'},
     {'icon': 'clock', 'warn': True, 'title': 'Not for recording', 'text': 'The phone is about 0.1 s late. Fine for listening. Useless for playing along. Like me.'},
     {'icon': 'hand', 'warn': True, 'title': 'Firewall', 'text': 'The first time, Windows or macOS asks whether your DAW may use the network. Say yes (private network).'}],
    [{'summary': 'The platforms\' targets', 'rows': [['SPOTIFY', '-14 LUFS, turned down only'], ['YOUTUBE', '-14 LUFS, turned down only'], ['APPLE MUSIC', '-16 LUFS, down and up'], ['TIKTOK, INSTAGRAM', 'about -14 LUFS (not published), the top cut']]}],
    sec_text='From the phone on the left to what you hear on the right.', env=None, cc74=False,
    disclaimer='STR34M1X by swtdr34mz, a SWTD AUDIO tool. Built on an idea from Mywpmusic, a user of the plugins. Platform targets are what they publish or what is commonly measured; they change now and then.')

# ================================================================================================== SCHULTZ ===
M['schultz'] = manual('schultz', 'SCHULTZ',
    'A mono analog-modelling synth in the spirit of the Waldorf Pulse: three oscillators, an overdriving mixer, a 24 dB ladder, four mod units, an arpeggiator. Plus PARA mode for up to 8 keys.',
    'Hi. I\'m <b>P0TI</b>. A mono synth dressed as a late-90s car stereo. Gloss, chrome, a display in four colours. Peak petrol-station luxury.',
    [{'no': 'STEP 1', 'title': 'Load it', 'text': 'Put SCHULTZ on an instrument track. It\'s under the maker <b>swtdr34mz</b>.'},
     {'no': 'STEP 2', 'title': 'Pick a sound', 'text': 'The bar at the top: <kbd>◀</kbd> <kbd>▶</kbd> or click the name for the list.', 'img': 'bar'},
     {'no': 'STEP 3', 'title': 'Use the faders', 'text': 'Below the radio, every parameter has its own fader. Grab <b>CUTOFF</b> in VCF. The radio and the faders always show the same values.'}],
    [S('BAR', 'The top bar', 'grey', 'bar', 'Programs and view.', [['STORE', 'Save your sound.'], ['LOAD .SYX / .MID', 'Load sounds from the real hardware.'], ['SAVE AS .SYX', 'Write your sound as a program dump.'], ['A- A+', 'Window size.'], ['FULL, RACK, FADERS', 'Both, only the radio front, only the faders.']]),
     S('FRONT', 'The car radio', 'blue', 'rack', 'The LCD shows a row of six parameters; keys 1-6 pick one, the big DATA knob turns it.', [
        ['BAND', 'The row: OSC, LFO/MIX, ENV 1/2, MOD, ARP/GLB, VCF/VCA (F + BAND: back).'], ['1-6, DATA', 'Pick a parameter, turn it.'], ['F', 'Each column\'s second parameter (in ENV 1/2: ENV 2).'],
        ['The LCD', 'Click a column, drag it, wheel; double-click resets. Click the name: the list.'], ['SEEK, DISP, MEMO', 'Program back / forward; the list; save.']]),
     S('OSC 1-3', 'Oscillators', 'orange', 'osc', 'Three of them.', [['SHAPE', 'Pulse, saw, triangle (osc 2: XMOD too).'], ['SEMI, TUNE', 'Pitch.'], ['PW', 'Pulse width.'], ['SYNC, KEYTRACK', 'Osc 2 synced; follows the keys.']]),
     S('MIX', 'Mixer', 'yellow', 'mix', 'Push it: the filter overdrives. Wanted.', [['OSC 1-3, NOISE', 'Levels.']]),
     S('VCF', 'Filter', 'red', 'vcf', 'A self-oscillating 24 dB ladder.', [['CUTOFF, RESO', 'Brightness; whistle.'], ['KEYTRK, ENV 1, VELO', 'Movement.'], ['MOD, MOD SOURCE', 'Extra modulation, and from where.']]),
     S('VCA', 'Amp', 'grey', 'vca', 'Loudness.', [['VOLUME, VELO, PAN', 'Loudness; harder = louder; place.']]),
     S('ENVELOPES', 'Envelopes', 'grey', 'env', 'ENV 1 for the filter, ENV 2 for the volume.', [['ATTACK DECAY SUSTAIN RELEASE', 'The usual four.'], ['KEYTRK', 'High notes faster.'], ['TRIGGER', 'Single or retrigger, 1 or 2.']]),
     S('LFO 1 / 2', 'LFOs', 'blue', 'lfo', 'Wobble.', [['SPEED, SHAPE', 'Speed; sine, tri, saw, pulse, S+H, clocked.'], ['DELAY', 'LFO 2 starts late.']]),
     S('PITCH', 'Pitch', 'yellow', 'pitch', 'Pitch things.', [['PITCH MOD, SOURCE', 'What wobbles the pitch.'], ['PORTA, MODE', 'Glide; normal or fingered.'], ['BEND', 'Bend range.']]),
     S('MOD 1-4', 'Mod units', 'orange', 'mod', 'Four slots: 16 sources × 16 destinations.', [['AMOUNT, SOURCE, DESTINATION', 'How much, from, to.']]),
     S('ARP', 'Arpeggiator', 'blue', 'arp', '16 rhythms.', [['ACTIVE', 'Off, on, hold.'], ['RANGE, TEMPO', '1-10 octaves; speed (MId = the DAW\'s).'], ['CLOCK, MODE', 'Note value or rhythm; up, down, alt, random, assign.']]),
     S('GLB', 'Global', 'grey', 'glb', 'Settings.', [['MASTER, CTRL X', 'Tuning; the CC for source 15.'], ['VOICES', 'MONO, or PARA: up to 8 keys through the one filter.'], ['QUALITY', 'ECO 1X to RENDER.']])],
    [{'icon': 'syx', 'title': 'Hardware sounds', 'text': 'LOAD .SYX / .MID reads program dumps of the real one. SAVE AS .SYX writes them back.'},
     {'icon': 'cc', 'title': 'CC 74', 'text': 'Moves the cutoff around the fader, not away from it.'}, SIZE, PHONE],
    [{'icon': 'ear', 'warn': True, 'title': 'MIX up + RESO up', 'text': 'Overdrive into self-oscillation. Loud. Car-stereo-at-a-red-light loud.'}, LOST, SAVEIT],
    [{'summary': 'Views', 'rows': [['FULL', 'The radio and the faders'], ['RACK', 'Only the radio front'], ['FADERS', 'Only the faders (the window can be bigger)']]},
     {'summary': 'Envelope triggers', 'rows': [['SINGLE 1 / 2', 'Starts only with a new phrase'], ['RETRIG 1 / 2', 'Starts with every note']]}],
    env='adsr', sec_text='The car radio on top, the faders below.',
    disclaimer='SCHULTZ by swtdr34mz. Its own instrument; not made, endorsed or supported by Waldorf or any other synthesizer maker.')

# ============================================================================================= SOLARIUM-23A ===
M['solaris-23'] = manual('solaris-23', 'SOLARIUM-23A',
    'A microtonal drone machine in the spirit of the Elta Music SOLAR 42N: eight voices, free tuning, ORBIT spinning each drone round the stereo field, a dual filter, distortion and a dual effector.',
    'Hi. I\'m <b>P0TI</b>. Drones. Hours of them. No beat, no end, no resolution. Honestly, the most relatable synth so far.',
    [{'no': 'STEP 1', 'title': 'Load it', 'text': 'Put SOLARIUM-23A on an instrument track. It\'s under the maker <b>swtdr34mz</b>.'},
     {'no': 'STEP 2', 'title': 'Pick a preset', 'text': 'The arrows at the top, or click the name for the list. 16 programs.', 'img': 'top'},
     {'no': 'STEP 3', 'title': 'Flip HOLD', 'text': 'Flip <b>HOLD</b> on a DRONE section: it sounds. No keys needed. Then turn <b>VOLT</b> and <b>SWIRL</b>. Then stare out of the window.'}],
    [S('DRONE 1, 2, 4, 5', 'Classic drones', 'orange', 'drone', 'Five saw oscillators each. Tune them freely: no semitones, chords, clusters, beating.', [
        ['ON, TUNE, PAN', 'Per oscillator: on/off, tuning, place in stereo.'], ['VOLT', 'All five down; past the middle they modulate each other.'],
        ['ATT, RLS', 'Fade in and out.'], ['TONE, DRIFT, SWIRL', 'Darker; wander; spin round the stereo field.'], ['HOLD, the key', 'Latched on, or only while held.']]),
     S('DRONE 3, 6', 'Chaos drones', 'blue', 'chaos', 'Sirens, birds, surf, wind.', [['rate, x10, fm amt', 'The square modulator.'], ['PITCH, high', 'The tone.'], ['fm, am, divider', 'How they combine.'], ['NOISE, S&amp;H', 'Noise in the tone; random steps.']]),
     S('VCO A / B', 'Two VCOs', 'red', 'vcoa', 'The playable part: touch plates or MIDI.', [['waveform, pw', 'Sine to pulse, smoothly.'], ['octave, tune, sub', 'Range; pitch; one octave down.'], ['sync, fm', 'A synced to B; B\'s FM from A.'], ['attack decay sustain release', 'Envelope. hold: always open; loop: like an LFO.']]),
     S('DUAL EFFECTOR', 'Dual effector', 'purple', 'dfx', '8 cartridges, 3 programs each. One on the left, one on the right.', [['Cartridge', 'Click: all 24 programs. Its lamps 1-2-3: the programs.'], ['X, Y, Z', 'The program\'s three settings, shared.'], ['BLEND, MASTER', 'Dry/wet; loudness.']]),
     S('VOICE MIXER', 'Voice mixer', 'grey', 'mixer', 'Pan and volume for all eight voices.', [['Top / bottom row', 'Pan; volume.']]),
     S('FILTER / DIST', 'Filter and distortion', 'orange', 'filter', 'Two 12 dB filters, left and right.', [['freq, res, lp/bp', 'Per side.'], ['link', 'The left\'s modulation moves both.'], ['dist, gain', 'Distortion: share and amount.']]),
     S('LFO A / B', 'LFOs', 'purple', 'lfo', 'Wobble.', [['sqr - tri, rate, range', 'Shape; speed; x1, x6, x10.'], ['dest, depth', 'Where; how much.']]),
     S('JOYSTICK', 'Joystick', 'pink', 'joystick', 'Drag it. Double-click: centre.', [['x dest, y dest', 'What each direction moves. The mod wheel moves Y.']]),
     S('5 STEP SEQ', 'Sequencer', 'yellow', 'seq', 'Five steps of voltage.', [['step 1-5, gate', 'Values; on/off per step.'], ['run, pulser, stages, clock', 'Start; speed; 3-5 steps; its own clock or the DAW\'s.'], ['dest, depth', 'Where; how much. VCO PLAY plays the VCOs.']]),
     S('ORBIT', 'Orbit', 'teal', 'orbit', 'What spins the drones round.', [['source', 'FREE (its own rate), LFO A/B, or the sequencer.'], ['rate, width', 'One turn in 100 s to 0.4 s; how wide.']]),
     S('TOUCH', 'Touch plates', 'cyan', 'touch', 'Play the VCOs. Arrows: octave.', [['EDIT, NOTE', 'Click a plate, turn NOTE: tune it freely, up to ±12 semitones.']]),
     S('DRONE VOICES', 'Drone voices', 'grey', 'voices', 'The drone keys, 1-6.', [['Click', 'Plays that drone while held.']]),
     S('KEYS / TUNING', 'Keys and tuning', 'grey', 'keys', 'Playing settings.', [['glide, bend', 'Slide; bend range.'], ['tune grid', 'FREE (microtonal) or SEMI.'], ['poly', 'Six voices, one per key.']])],
    [{'icon': 'zoom', 'title': 'Section zoom', 'text': 'Click a section\'s name tab (the magnifier): it fills the window.'}, SIZE, PHONE],
    [{'icon': 'ear', 'warn': True, 'title': 'VOLT past the middle', 'text': 'The oscillators start modulating each other. Gets rough.'},
     {'icon': 'clock', 'warn': True, 'title': 'HOLD', 'text': 'Drones on HOLD never stop. That\'s the whole point. Of drones, not of life. Probably.'}, LOST, SAVEIT],
    [{'summary': 'The 8 effect cartridges', 'rows': [['NEBULA', 'Shimmer, cloud, hall'], ['ORBIT', 'Echoverb, tape, pitch delay'], ['PULSAR', 'Tremolo, chorus, phaser'], ['COMET', 'Autowah, resonator, formant'], ['GRAVITY', 'Octaver, harmonizer, freeze'], ['VOID', 'Black hole, grains, space delay'], ['AURORA', 'Ring mod, S&amp;H ring, fold'], ['DUST', 'Crush, vinyl, radio']]}],
    sec_text='Drones on the left, effects and filters in the middle, VCOs and chaos drones on the right, modulation below, touch plates at the bottom.',
    disclaimer='SOLARIUM-23A by swtdr34mz. Inspired by the drone machines of the 2020s; not made, endorsed or supported by any of their makers.')

# ================================================================================================= DROHNE ===
M['drohne'] = manual('drohne', 'DROHNE',
    'A drone synth in the spirit of the Neutral Labs Queen Elmyra: eight voices that drift and beat like analog, touch plates, a patch field, a stereo tube and filter with component cards, a step sequencer and three living tubes.',
    'Hi. I\'m <b>P0TI</b>. This one only does drones. Long, warm, endless ones. Finally a synth that understands how I feel on a Monday.',
    [{'no': 'STEP 1', 'title': 'Load it', 'text': 'Put DROHNE on an instrument track. It\'s under the maker <b>swtdr34mz</b>.'},
     {'no': 'STEP 2', 'title': 'Pick a program', 'text': 'Turn <b>SELECT</b> on the home page of the display, or click the name for the list. 12 drones.', 'img': 'display'},
     {'no': 'STEP 3', 'title': 'Touch a plate', 'text': 'Hold a <b>touch plate</b> (or keys C3 to G3): its voice swells in. Press <b>SEL/DRONE</b> and it keeps going without you. Like me.', 'img': 'plates'}],
    [S('VOICES', 'Eight voices', 'red', 'voice', 'Each column is one voice: three oscillators, its own envelope, its own two effects.', [
        ['AMP', 'The voice\'s level (the fader).'], ['MOD', 'Up: the voice goes silent and becomes a modulation source for the matrix.'],
        ['PAN', 'Its place left to right.'], ['TUNE', 'Its pitch, quantised to the scale set in OPT/CFG (or free).'],
        ['WAV', 'The wave: sine, triangle, saw, square, morphing. In CHORD: the chord. In NOISE: its colour.'],
        ['CTL1', 'WAVE, SUPER: how far the oscillators beat apart. FM: index. RESO: resonance. CHORD: the wave. NOISE: the band.'],
        ['CTL2', 'WAVE, SUPER: the sub. FM: feedback. RESO: noise against saw. CHORD: drift. NOISE: crush.'],
        ['LED', 'Lights while the voice sounds.'], ['SEL/DRONE', 'Click: the voice holds by itself (DRONE). It also selects it for the display.'],
        ['ENV', 'Fade in and out, together: left is quick, right is slow and endless.']]),
     S('TOUCH', 'Touch plates', 'cyan', 'plates', 'Two plates per voice, the grille between them glows while it sounds.', [
        ['Click and hold', 'Plays the voice; lower on the plate is stronger.'], ['Keys, pads', 'In KEYS = VOICE, C3 to G3 play voices 1 to 8. In PITCH: eight mono synths across the keyboard.']]),
     S('CHAIN', 'Left and right chain', 'orange', 'chain', 'The voices go through a tube, a filter and an effect, left and right on their own.', [
        ['BITE', 'The tube: warm, then hot, then angry.'], ['RESO, CUTOFF', 'The filter (LP, BP or HP in OPT/CFG); a component CARD flavours its resonance.'],
        ['CTL1, CTL2', 'The effect\'s two settings (it is chosen in OPT/CFG).'], ['MIX', 'Dry to wet.'],
        ['LINK', 'The toggles on the right: up, that knob follows the left.'], ['VOLUME', 'All of it.']]),
     S('PATCH FIELD', 'Patch field', 'teal', 'patch', 'The jacks at the top. Click one: the modulation matrix opens with that route.', [
        ['GATE PAN ENV OUT', 'A voice\'s outputs: its gate, its pan, its envelope, its sound.'], ['TUNE WAV CTL1 CTL2', 'A voice\'s inputs.'],
        ['BITE, VCF, FX', 'The chain\'s inputs and outputs in the middle.'], ['CARD', 'The filter\'s component card: DIODE, GERMANIUM, CAP, LED, LDR, ZENER.']]),
     S('DISPLAY', 'Display and keys', 'purple', 'display', 'Everything that has no knob lives here.', [
        ['SELECT, VALUE', 'Choose a line; change it. On the home page SELECT changes the program.'],
        ['FX/SEQ', 'The selected voice: mode, its effects, mod shape, its sequence.'], ['BACK/MULT', 'The modulation matrix (8 slots). Again: back home.'],
        ['OPT/CFG', 'Scale, keys, glide, filter type, card, routing, the effects, sequencer, LFOs and their sync, outputs.'],
        ['P01', 'The program number.']]),
     S('SEQUENCER', 'Step sequencer', 'yellow', 'display', 'Each voice records its own TUNE steps. Different lengths drift against each other.', [
        ['Record', 'FX/SEQ, then the line SEQ. Set TUNE, press FX/SEQ: one step (the key blinks). Again and again, up to 128.'],
        ['Store', 'BACK/MULT. SEQ CLEAR empties it.'], ['Play', 'OPT/CFG: SEQ PLAY. SEQ RATE: 4 bars to 1/16, to your DAW\'s tempo and bars.']]),
     S('TUBES', 'The three tubes', 'pink', 'tubes', 'They breathe, flicker and crackle by themselves. The more you play, the more they crackle.', [
        ['The lamp below', 'Behind the brass mesh: a slow warm breath.']])],
    [ZOOM, SIZE, {'icon': 'save', 'title': 'Your sounds', 'text': 'Click the program name: save your own, open a folder, import patches.'}],
    [{'icon': 'ear', 'warn': True, 'title': 'BITE and RESO at full', 'text': 'Loud and rough. A guard keeps it under -3 dBFS, your ears still deserve better.'},
     {'icon': 'clock', 'warn': True, 'title': 'DRONE', 'text': 'A voice on DRONE never stops. That\'s the point. Press it again to let go.'}, LOST, SAVEIT],
    [{'summary': 'The six modes', 'rows': [['WAVE', 'Two waves a hair apart and a sub: slow beating'], ['FM', 'Soft FM, glassy to metallic'], ['RESO', 'Resonators bowed by noise'], ['CHORD', 'Chords in just intonation'], ['SUPER', 'Seven saws a voice'], ['NOISE', 'Wind: coloured, crushed noise']]},
     {'summary': 'Made for drones', 'rows': [['Drift', 'Every oscillator drifts a little, like an analog one'], ['Width', 'The oscillators spread left and right; mono stays whole'], ['Warmth', 'Lows up, highs down, a soft tape-like saturation']]}],
    concept=None, env=None, cc74=False,
    sec_text='Patch field on top, the chain below it, eight voices left and right, the tubes, display and keys in the middle, touch plates at the bottom.',
    disclaimer='DROHNE by swtdr34mz. Inspired by the drone synths of Neutral Labs; not made, endorsed or supported by them.')

# ================================================================================================ FR4NKY ===
M['fr4nky'] = manual('fr4nky', 'FR4NKY',
    'The monster synth lab: one polysynth stitched together from the parts of other swtdr34mz synths. Every section is a slot; pick which synth donates it, swap parts while you play, and earn new parts by using the lab.',
    'Hi. I\'m <b>P0TI</b>. Someone took a dozen synths apart and sewed them back together into one. Now it\'s alive. I\'m not sure that was a good idea. Nobody asked me.',
    [{'no': 'STEP 1', 'title': 'Load it', 'text': 'Put FR4NKY on an instrument track. It\'s under the maker <b>swtdr34mz</b>.'},
     {'no': 'STEP 2', 'title': 'Pick a sound', 'text': 'The arrows next to the name step through the presets; click the name for the list. <b>Init Patch</b> is the blank start.', 'img': 'header'},
     {'no': 'STEP 3', 'title': 'Swap a part', 'text': 'Click a section\'s <b>FROM</b> plate and choose another donor. The sound and the look change. While you play. Monsters don\'t wait.', 'img': 'osc'}],
    [S('OSC', 'Oscillators', 'orange', 'osc', 'Two oscillators from the donor in the FROM plate. Names follow the donor: its waves, its character knob.', [
        ['WAVE A', 'Oscillator A\'s waveform (the screen below names it).'], ['WAVE B', 'Oscillator B\'s waveform.'], ['CHARACTER', 'The donor\'s own knob (SLOP, DETUNE, RING MOD ...): what makes it that synth.'],
        ['TUNE B, FINE B', 'Oscillator B in semitones; and a hair beside A.'], ['OCTAVE', 'Both oscillators up or down.'],
        ['MIX A/B', 'A to B.'], ['FM A>B', 'A bends B: metal, bells.'], ['SUB', 'An octave below.'], ['NOISE', 'Hiss.'], ['SYNC B>A', 'B restarts with A: tearing leads.'],
        ['FROM', 'The plate at a section\'s top right: which synth donates the part. Click it for another, or EMPTY.']]),
     S('POLY MOD', 'Poly Mod', 'red', 'polymod', 'Prophet-style: the filter envelope and oscillator B move oscillator A and the filter, per voice.', [
        ['FILT ENV', 'How much the filter envelope moves the destinations.'], ['OSC B', 'How much oscillator B moves them.'],
        ['FREQ A', 'Destination: A\'s pitch.'], ['WAVE A', 'Destination: A\'s wave.'], ['FILTER', 'Destination: the cutoff.'], ['PAN SPREAD', 'The voices spread left and right.']]),
     S('FILTER', 'Filter', 'green', 'filter', 'The donor\'s filter, with its own types.', [
        ['TYPE', 'The donor\'s own filter types.'], ['CUTOFF', 'Bright or dark.'], ['RESONANCE', 'The whistle at the cutoff.'],
        ['ENV AMOUNT', 'How much the filter envelope opens it.'], ['KEY TRACK', 'High notes brighter.'], ['VELOCITY', 'Play harder: brighter.'],
        ['DRIVE', 'Dirt into the filter.'], ['POST DRIVE', 'Dirt after it (PIPAPO).'], ['STEREO', 'Left and right filters apart (CRUISE).'], ['SPACING', 'MATRATZE: how far its two ladders sit apart.']]),
     S('ENV', 'Envelopes', 'yellow', 'env', 'Left the filter envelope, right the amp envelope.', [
        ['FILTER ENV ATTACK, FILTER ENV DECAY, FILTER ENV SUSTAIN, FILTER ENV RELEASE', 'How fast the filter opens; how fast it falls back; where it stays while you hold; how it closes after.'],
        ['AMP ENV ATTACK, AMP ENV DECAY, AMP ENV SUSTAIN, AMP ENV RELEASE', 'How fast it fades in; how fast it falls; the level while you hold; how long it rings after.'],
        ['AMP VELOCITY', 'Play harder: louder.']]),
     S('LFO', 'LFO 1', 'blue', 'lfo', 'A slow wobble for every voice.', [
        ['RATE', 'Its speed.'], ['SHAPE', 'Triangle, saw, square or random'], ['RETRIG', 'On: it starts from zero with every key.'],
        ['PITCH', 'Vibrato.'], ['FILTER', 'Wah.'], ['WAVE', 'Moves the waveform.']]),
     S('MOD', 'Mod matrix', 'purple', 'mod', 'Four routes: a source moves a destination by an amount.', [
        ['LFO 2 RATE', 'The second LFO\'s speed (its shape below).'], ['RETRIG', 'LFO 2 starts from zero with every key.'],
        ['SOURCE', 'What moves: LFO, envelopes, velocity, mod wheel or key'], ['DESTINATION', 'What gets moved.'], ['AMOUNT', 'How much, either way.']]),
     S('GLOBAL', 'Global', 'grey', 'global', 'The whole instrument.', [
        ['VOLUME', 'Loudness.'], ['GLIDE', 'Notes slide into each other.'], ['VINTAGE', 'Age: the voices drift and differ like old analog cards.'],
        ['VOICES', '8 or 16.'], ['UNISON', 'All voices on one note: huge.'], ['DETUNE', 'How far the unison voices spread.'], ['BEND', 'The pitch bend range.'],
        ['-1 OCT', 'LOW SPLIT: the bass an octave down.'], ['SPLIT', 'LOW SPLIT: keys under this note play the bass (C3 to start).'], ['LEVEL', 'LOW SPLIT: the bass\'s level; at zero it\'s off and every key plays the pad.'],
        ['SAVE', 'Your own preset, kept through every update.'], ['SHARE', 'The patch and its last 10 seconds into a folder, and the FR4NKY post in Discord\'s #presets forum opens: drag both in.']]),
     S('FX', 'The effect slots', 'teal', 'fx', 'Seven slots in a row: each one empty or fitted with an effect from a donor. The arrows move a slot left or right in the chain.', [
        ['DIST AMOUNT', 'Grit.'], ['CHORUS RATE, CHORUS DEPTH, CHORUS MIX', 'Speed; width; how much.'],
        ['LO-FI WOW, LO-FI DEPTH, LO-FI DRIVE', 'Tape wobble; how old the tape is; tape saturation.'],
        ['DELAY TIME, DELAY FEEDBACK, DELAY MIX', 'The echo\'s time; how often it repeats; how loud.'], ['DIFFUSION', 'Echoes smear into a cloud.'], ['DELAY CHARACTER', 'Clean digital to dark tape.'], ['DELAY CHORUS', 'The echoes wobble.'],
        ['REVERB MIX, REVERB DECAY, PRE-DELAY', 'How much room; how long; a gap before it.'], ['ERA', 'TIMEZONE\'s five rooms through time.'], ['SHIMMER', 'SCHALL&RAUM: the tail climbs an octave each time round.'], ['MORPH', 'TIMEZONE: the room changes shape.'], ['SIZE', 'The hall\'s size.'], ['BRIGHT', 'The plate\'s brightness.'],
        ['CHORUS TYPE, CHORUS MODE, CHORUS FEEDBACK', 'PIPAPO\'s chorus kinds; its modes; its feedback.'],
        ['THRESHOLD, RATIO, GAIN', 'The compressor: when it squeezes; how hard; make-up.'], ['RESPONSE', 'Slow, medium, fast.'], ['DJ FILTER', 'Left low-pass, right high-pass.'], ['BLEND', 'Dry to processed.'],
        ['SOLARIUM FX LEFT, SOLARIUM FX RIGHT', 'SOLARIUM\'s two effects; their knobs change with the effect.']]),
     S('DRONE', 'Drone', 'pink', 'drone', 'A second instrument that never stops: a drone from DROHNE, SOLARIUM or FIKH-ST, or COLLAPSE\'s physics drum machine running by itself, at your tempo.', [
        ['PITCH', 'Its pitch in semitones.'], ['TONE', 'Its colour.'], ['MOTION', 'How much it moves by itself.'], ['MASS', 'COLLAPSE: light and nervous to heavy and slow.'], ['MUTATE', 'COLLAPSE: the pattern erodes, morphs and swarms.'], ['CUTOFF', 'A soft low-pass, made for drones.'], ['LEVEL', 'How loud.'], ['PROGRAM', 'Which drone of the donor.'], ['RUN', 'On: it sounds. Off: silence.']]),
     S('PLATES', 'Touch plates', 'cyan', 'plates', 'Twelve plates: one octave of SOLARIUM\'s oscillators to play with the mouse.', [
        ['TOUCH PLATES', 'Click and hold a plate: it plays its note.'], ['OCTAVE', 'Which octave.'], ['WAVE A', 'The first oscillator\'s wave.'], ['WAVE B', 'The second oscillator\'s wave.'], ['RELEASE', 'How long it rings.'], ['LEVEL', 'How loud.']])],
    [ZOOM, SIZE, {'icon': 'save', 'title': 'Your sounds', 'text': '<b>SAVE</b> next to the name: your own presets, kept through every update.'},
     {'icon': 'ear', 'title': 'SHARE', 'text': 'Play your patch, press <b>SHARE</b>: the patch and its last 10 seconds land in a folder, and the FR4NKY post in Discord\'s <b>#presets</b> forum opens. Drag both in. Patch of the Month is waiting.'},
     {'icon': 'hand', 'title': 'The lab\'s loot', 'text': 'A fresh lab has ten parts: PROBLEM 6, PIPAPO and SOLARIUM oscillators, KONSEQUENT 73 filter, PROBLEM 6 chorus, PIPAPO hall and SCHALL&RAUM, DRUMFRUIT drive, HEXENKESSEL master, the COLLAPSE drone. Change a part, save a preset, use them all, SHARE, spend time: the rest unlocks, step by step. Each menu says how far you are. The factory presets too: INIT and three to start, one more with every second part.'}],
    [{'icon': 'fire', 'warn': True, 'title': 'RESONANCE and DRIVE at full', 'text': 'Loud and rough. A guard keeps it under the ceiling, your ears still deserve better.'},
     {'icon': 'clock', 'warn': True, 'title': 'DRONE', 'text': 'A drone never stops. That\'s the point. Set its slot to EMPTY to let it go.'}, LOST, SAVEIT],
    [{'summary': 'The donors', 'rows': [['Oscillators', 'PROBLEM 6, TREEGONE, PIPAPO, KONSEQUENT 73, DURST, YR-1998, SOLARIUM-23A, DR34MLESS'], ['Filters', 'PROBLEM 6, TREEGONE, PIPAPO, KONSEQUENT 73, DURST, F1VE, CRUISE, MATRATZE'], ['Effects', 'DRUMFRUIT, PIPAPO, PROBLEM 6, F1VE, CRUISE, TIMEZONE, SCHALL&RAUM, SOLARIUM-23A, HEXENKESSEL'], ['Drones', 'DROHNE, SOLARIUM-23A, FIKH-ST, COLLAPSE']]},
     {'summary': 'Analog on top', 'rows': [['Voice cards', 'Every voice slightly different, like real analog cards (VINTAGE)'], ['Output', 'A gentle EQ, exciter and console saturation at the end']]}],
    concept={'nav': 'The idea', 'title': 'Slots and donors', 'text': 'Every section is a <b>slot</b>. The plate at its top right says <b>FROM</b> which synth the part comes. Click it: another synth donates the part, with its sound and its look.',
             'cards': [{'l': 'OSC', 'small': 'the source', 'c': C['orange']}, {'l': 'VCF', 'small': 'the colour', 'c': C['green']}, {'l': 'FX', 'small': 'seven slots', 'c': C['teal']}, {'l': 'HUM', 'small': 'the drone', 'c': C['pink']}],
             'signs': [{'icon': 'hand', 'title': 'FROM', 'text': 'Click: the donors for this slot. EMPTY takes the part out.'}, {'icon': 'ear', 'title': 'Locked parts', 'text': 'Greyed out in the menu, with what unlocks them.'}],
             'say': 'Mix a PROBLEM 6 oscillator with a KONSEQUENT filter and a TIMEZONE hall. In real life that costs a fortune and a soldering iron. Here it costs a click. Life is unfair. Mostly to knobs.'},
    sec_text='Sound sections on top, the effect slots in a row below them, the drone and the touch plates at the bottom.',
    disclaimer='FR4NKY by swtdr34mz.')

# ================================================================================================ SUPERLOVA ===
M['superlova'] = manual('superlova', 'SUPERLOVA',
    'A polysynth in the spirit of the Novation Supernova II, in lime: three oscillators with HARDNESS and virtual sync, ring mod, special dual filters, three envelopes, seven effects. Up to 32 voices.',
    'Hi. I\'m <b>P0TI</b>. This one is lime green. Very lime. So green it hurts. I\'m a grey knob. We don\'t talk.',
    [{'no': 'STEP 1', 'title': 'Load it', 'text': 'Put SUPERLOVA on an instrument track. It\'s under the maker <b>swtdr34mz</b>.'},
     {'no': 'STEP 2', 'title': 'Pick a sound', 'text': 'Turn the upper <b>data</b> knob, or click the display for the list.', 'img': 'display'},
     {'no': 'STEP 3', 'title': 'Pick, then turn', 'text': 'Like on the Supernova: press a button to choose <i>what</i>, then turn the knob. Try the <b>frequency</b> knob in Filter.'}],
    [S('TOP', 'Programs', 'grey', 'top', 'The top row.', [['prog, find', 'Programs; the list.'], ['global', 'Settings.'], ['compare, write', 'Hear the saved version; save your own.']]),
     S('DISPLAY', 'Display and data', 'cyan', 'display', 'Every section\'s <b>menu</b> button shows its pages here.', [['page ▲ ▼', 'Turn the pages.'], ['data (top / bottom)', 'Set the upper / lower line. Without a menu: top = program, bottom = last parameter.']]),
     S('ARPEGGIATOR', 'Arpeggiator', 'pink', 'sec1', 'Hold a chord, it plays the notes.', [['on/off, latch, mute', 'On; keep playing; silence.'], ['speed, gate time', 'Speed; note length.'], ['key sync', 'Restart with each chord.']]),
     S('OSCILLATORS', 'Oscillators', 'red', 'sec5', 'Choose with buttons, set with knobs.', [['osc 1, 2, 3, 1*3, 2*3, noise', 'Which part the modulation matrix and tune edit.'], ['square, saw, special', 'Wave.'], ['fm', 'FM instead of ring mod.'], ['solo, copy, unison', 'Hear one; copy; up to 8 voices stacked.']]),
     S('TUNE', 'Tune', 'red', 'sec6', 'For the selected oscillator.', [['oct / semi, cents', 'Pitch.']]),
     S('VOICE CONTROL', 'Voice control', 'red', 'sec7', 'Glide.', [['portamento', 'Slide time.']]),
     S('MODULATION', 'Oscillator modulation', 'red', 'sec8', 'Left: the target. Right: the source.', [['mix, pitch, width, sync, hardness', 'What changes. Hardness: from a soft sine to every sharp edge.'], ['lfo 1, lfo 2, env 2, env 3, wheel', 'What moves it.'], ['level, mod', 'Base value; modulation depth. Used routes glow softly.']]),
     S('FILTER', 'Filter', 'blue', 'sec9', 'Bright or dark.', [['12dB, 18dB, 24dB', 'Slope.'], ['low, band, high, special', 'Type; or one of nine dual filters.'], ['frequency, resonance', 'Brightness; whistle.'], ['overdrive, Q norm', 'Dirt; keeps the level when resonance goes up.']]),
     S('FILTER MOD', 'Filter modulation', 'blue', 'sec10', 'Same idea as the oscillators.', [['freq, reso/width', 'How much the chosen source moves them.']]),
     S('PART EDIT', 'Part edit', 'blue', 'sec4', 'Settings for the sound.', [['tune, velocity, output, midi, polyphony, range', 'Open their pages.']]),
     S('LFOs', 'LFOs', 'blue', 'sec11', 'Two, up into audio.', [['lfo 1, lfo 2', 'Which one.'], ['square, saw, tri, s/h', 'Shape.'], ['slow, normal, fast', 'Range.'], ['speed, delay', 'Speed; starts late.']]),
     S('ENVELOPES', 'Envelopes', 'green', 'sec12', 'Three of them. Env 1 = volume.', [['env 1, env 2, env 3', 'Which one the knobs set.'], ['attack decay sustain release', 'The four.'], ['velocity, delay/level, track', 'Harder = more; delay (env 1: program level); keyboard.'], ['trigger, overload', 'Multi trigger; poly limit.']]),
     S('EFFECTS', 'Effects', 'red', 'sec13', 'Seven effects in every program.', [['distortion, reverb, chorus/phaser, delay, pan/trem, comb/EQ', 'Knob = amount, menu = its pages.']]),
     S('PROGRAMS', 'Programs keypad', 'grey', 'sec3', 'Type a number.', [['0-9, -1, +1', 'Three digits, or step.'], ['bank', 'A = factory, U = your own.'], ['faders, 4:3, phone', 'Fader view; smaller layout; phone remote.']])],
    [{'icon': 'cc', 'title': 'CC 74', 'text': 'Moves the cutoff around the knob, not away from it.'}, ZOOM, SIZE, PHONE],
    [{'icon': 'ear', 'warn': True, 'title': 'overdrive + distortion', 'text': 'Both up: very loud. And still very green.'},
     {'icon': 'voices', 'warn': True, 'title': '32 voices + unison 8', 'text': 'Your CPU will notice.'}, LOST, SAVEIT],
    [{'summary': 'Not in yet', 'rows': [['Vocoder, audio inputs', 'Need an audio input on the plugin'], ['Performances', 'One sound per instance'], ['Arp pattern banks', 'Instead: up, down, up/down, order, random, chord over 1-4 octaves']]}],
    env='adsr', sec_text='Each lime box is a section. Click a section\'s name to zoom.',
    disclaimer='SUPERLOVA by swtdr34mz. An independent tribute; Supernova II is a product of Novation, who have nothing to do with this plugin.')

# ===================================================================================================== OASE ===
M['oase'] = manual('oase', 'OASE',
    'A big analog-style polysynth as a desktop instrument: two oscillators with their waves switched in together, two filters fed in series or parallel, three seven-stage envelopes on faders, an eight-slot matrix and a ribbon. Up to 32 voices, MPE.',
    'Hi. I\'m <b>P0TI</b>. A knob. They called this one OASE. An oasis. For you, maybe. For me it\'s a desert of knobs, and I\'m the one nobody turns.',
    [{'no': 'STEP 1', 'title': 'Load it', 'text': 'Put OASE on an instrument track. It\'s under the maker <b>swtdr34mz</b>.'},
     {'no': 'STEP 2', 'title': 'Pick a sound', 'text': 'Click the display for the list, or use <b>prog -</b> / <b>prog +</b> under it.', 'img': 'sec5'},
     {'no': 'STEP 3', 'title': 'Turn something big', 'text': 'The big <b>freq</b> knob in FILTER 2. Then <b>resonance</b>. Then smile.'}],
    [S('MASTER', 'The name and Master', 'grey', 'sec0', 'The bare metal on the left.', [['phone, faders', 'Phone remote; every parameter on one page.'], ['compact', 'Three rows instead of the long top: fits a 1920 x 1080 screen. The first view.'], ['graphite, blue lcd', 'Champagne or graphite panel; yellow or blue display. Both remembered.'], ['volume, tune', 'How loud; the whole instrument a little up or down.']]),
     S('OSC 1', 'Oscillator 1', 'teal', 'sec2', 'Waves are switches: any number at once.', [['sqr, saw, tri, sine', 'On or off. Two or more: richer.'], ['semitone, cents, fine', 'Tuning.'], ['pulse width, pwm', 'The square\'s width; LFO 2 moving it.'], ['osc 2 fm', 'OSC 2 shakes OSC 1\'s pitch at audio rate: bells and metal.'], ['sync (hard / soft)', 'OSC 1 restarted or turned back by OSC 2.']]),
     S('OSC 2', 'Oscillator 2', 'teal', 'sec3', 'Same as OSC 1.', [['env 1 amount', 'The pitch envelope, + or -.'], ['osc 1, osc 2, both', 'Which oscillator ENV 1 bends.']]),
     S('DISPLAY', 'Display and programs', 'cyan', 'sec5', 'The middle.', [['1 to 8', 'The soft knobs: they set what the display shows.'], ['global, matrix', 'Voices, bend, unison voices, MPE; the matrix (press again: sources, destinations, amounts).'], ['prog -, prog +', 'The previous or next program. Click the display for the list.'], ['compare', 'The program as stored, and back to your edit.'], ['store', 'Saves your own program; name it on the display.']]),
     S('FILTER 1', 'Filter 1 (12 dB)', 'green', 'sec6', 'A multimode filter: low, high and band pass all at once.', [['freq, resonance', 'Brightness; whistle.'], ['env 2 amount, key track', 'ENV 2 opens or closes it; high notes brighter.'], ['bypass', 'Both filters left out.']]),
     S('FILTER 2', 'Filter 2 (24 dB)', 'green', 'sec7', 'A fat low pass.', [['feed: mix, notch, bp', 'Fed from the mix (beside FILTER 1), FILTER 1\'s notch (after it) or its band pass. None lit: off.']]),
     S('OUTPUT', 'Output and voice', 'orange', 'sec8', 'What comes out.', [['f1 low / high / band', 'FILTER 1\'s three outputs. Low + high: a notch.'], ['invert', 'The band pass turned over.'], ['f2 low', 'FILTER 2.'], ['direct (sine 1, sine 2, ring, mix)', 'Something unfiltered on top.'], ['pan, spread', 'Left or right; the voices across the stereo field.'], ['level', 'The program\'s loudness.']]),
     S('LFOs', 'LFOs and S&H', 'blue', 'sec1', 'Three LFOs and a sample & hold.', [['rate, amount', 'Speed; how much it moves its target (+ or -).'], ['view', 'Its page on the display: shape, sync, trigger (free / key / random), target. LFO 1 also has a delay; LFO 2 also drives the PWM.']]),
     S('SOURCES', 'Sources', 'orange', 'sec4', 'What goes into the filters.', [['osc 1, sub 1, osc 2, sub 2', 'The oscillators and a square an octave under each.'], ['ring mod', 'OSC 1 times OSC 2.'], ['noise (white, pink, red)', 'Hiss, softer hiss, rumble.'], ['feedback', 'The voice\'s own output back in. Growl.']]),
     S('EFFECTS', 'Effects, ribbon, keys, clock', 'cyan', 'sec5', 'The right end.', [['on/off, dist, phaser, chorus, delay, reverb', 'All effects on or off; each key puts its effect on the display. Lit softly: in use.'], ['ribbon, hold', 'Slide a finger: a modulation source (set it in the matrix). Hold keeps it where you left it.'], ['keys: poly, mono, unison', 'The key cycles through them.'], ['detune, glide, glide on, legato', 'Unison spread; portamento time, on, only between held notes.'], ['tempo, arp, view, hold, host', 'The clock; the arpeggiator on, its page, holding, following the DAW.']]),
     S('ENV 1 PITCH', 'Envelope 1 (pitch)', 'purple', 'sec9', 'Seven stages instead of four, on faders.', [['delay', 'Waits before it starts.'], ['attack', 'Up to the top.'], ['decay 1, d2 level', 'Down to the D2 LEVEL.'], ['decay 2, sustain', 'On to the sustain, held while the key is down.'], ['release 1, r2 level, release 2', 'After the key: to the R2 LEVEL, then to silence.'], ['loop, dyn', 'From the end of decay 2 back to the start while the key is down; how much playing harder makes it bigger.']]),
     S('ENV 2 FILTER', 'Envelope 2 (filter)', 'purple', 'sec10', 'The same seven stages, for the filters\' ENV 2 AMOUNT.', [['loop', 'A looping filter envelope: rhythm without an LFO.']]),
     S('ENV 3 AMP', 'Envelope 3 (amp)', 'purple', 'sec11', 'The same, for the loudness.', [['dyn', 'How much playing harder makes it louder.']])],
    [{'icon': 'cc', 'title': 'CC 74', 'text': 'Moves both filters around their knobs, not away from them.'}, ZOOM, SIZE, PHONE,
     {'icon': 'voices', 'title': 'MPE', 'text': 'GLOBAL page: MPE on. Each note gets its own bend, pressure and slide.'}],
    [LOUD, {'icon': 'ear', 'warn': True, 'title': 'Feedback + distortion', 'text': 'Both up: a sandstorm. Loud.'},
     {'icon': 'voices', 'warn': True, 'title': '32 voices + unison 16', 'text': 'Your CPU will need water.'}, LOST, SAVEIT],
    [{'summary': 'Not in yet', 'rows': [['Sequencer, multitimbral parts', 'One sound per instance; the arpeggiator is in'], ['Ramps, tracking curves', 'The LFOs, S&H and matrix cover most of it']]}],
    env=None, sec_text='Each coloured field is a section. Click a section\'s name to zoom.',
    disclaimer='OASE by swtdr34mz.')

# ================================================================================================= TREEGONE ===
M['treegone'] = manual('treegone', 'TREEGONE',
    'A 6 or 12-voice polysynth in the spirit of the Sequential Trigon-6: three oscillators per voice, three filters (OTA, ladder, state variable), Poly Mod, Vintage, two effects. Loads Trigon .syx.',
    'Hi. I\'m <b>P0TI</b>. Three oscillators per voice. A trigon. Three sides. Like me: tired, more tired, asleep.',
    [{'no': 'STEP 1', 'title': 'Load it', 'text': 'Put TREEGONE on an instrument track. It\'s under the maker <b>swtdr34mz</b>. No keys on the panel: play it from your keyboard or the DAW.'},
     {'no': 'STEP 2', 'title': 'Pick a sound', 'text': 'PREV / NEXT in PROGRAMS, or the keys 0-9. 24 factory programs.', 'img': 'sec13'},
     {'no': 'STEP 3', 'title': 'Change the filter', 'text': 'Press <b>TYPE</b> in FILTER: three filters, three characters. Then CUTOFF. Same knob, three moods. More than I have.'}],
    [S('VOLUME', 'Volume', 'grey', 'sec9', 'Top left.', [['VOLUME', 'Loudness.']]),
     S('AFTERTOUCH', 'Aftertouch', 'pink', 'sec0', 'Push the keys down.', [['AMOUNT', 'How much (also negative).'], ['FREQ 1-3, FILTER, AMP, LFO, FX MIX A/B', 'Where it goes.']]),
     S('LFO', 'LFO', 'purple', 'sec1', 'Wobble. The mod wheel adds more.', [['FREQUENCY, LFO SYNC', 'Speed; in time.'], ['SHAPE', 'Triangle, saw, reverse saw, square, random.'], ['AMOUNT', 'How much.'], ['FREQ 1-3, PW 1-3, FILTER, AMP', 'Where to.']]),
     S('POLYMOD', 'Poly Mod', 'purple', 'sec2', 'Osc 3 and the filter envelope move things. Bells, growls.', [['OSC 3 AMOUNT, FILTER ENV', 'How much from each.'], ['FREQ 1-3, PW 1-2, FILTER, FDBK', 'Where to.']]),
     S('OSCILLATORS', 'Three oscillators', 'blue', 'sec3', 'Triangle, saw and pulse at once, each switchable.', [['OCTAVE, PITCH', 'Range; tuning.'], ['PULSE WIDTH, VOLUME', 'Width; level.'], ['SYNC OSC 2', 'Hard sync.'], ['NOISE', 'Hiss.'], ['FDBK &lt;&gt; DRIVE', 'Left: feedback into the filter. Right: drive.'], ['KEYBOARD (osc 3)', 'Osc 3 ignores the keys: a drone or an LFO.']]),
     S('FILTER', 'Filter', 'orange', 'sec4', 'Three filters to pick.', [['TYPE', 'LP1 OTA, LP2 ladder, SVF.'], ['CUTOFF, RESONANCE, ENV AMT', 'Brightness; whistle; envelope.'], ['SVF MODE, 2 POLE', 'LP to BP to HP; the ladder\'s softer mode.'], ['ATTACK … RELEASE, VELOCITY, KEYBOARD', 'The filter envelope.']]),
     S('AMPLIFIER', 'Amplifier', 'green', 'sec5', 'Volume over time.', [['ATTACK DECAY SUSTAIN RELEASE', 'The four. Picture below.'], ['VELOCITY', 'Harder = louder.']]),
     S('CLOCK', 'Clock', 'red', 'sec6', 'Tempo.', [['DIVIDE, BPM, TAP', 'Note value; speed; click it in.']]),
     S('EFFECTS', 'Effects', 'teal', 'sec7', 'A then B.', [['A / B, TYPE', 'Which one; delays, chorus, phasers, flangers, ring mod (B: rooms too).'], ['1, 2, SYNC, DRY &lt;&gt; WET', 'Its settings; in time; amount.']]),
     S('ARPEGGIATOR', 'Arpeggiator', 'yellow', 'sec8', 'Hold a chord.', [['ON/OFF, OCTAVES, MODE', 'On; 1-3; up, down, up/down, random, assign.']]),
     S('PROGRAMS', 'Programs', 'grey', 'sec13', 'Sounds.', [['PREV, NEXT, 0-9, BANK, TENS', 'Pick a program.'], ['SOURCE', 'TREEGONE, TRIGON .SYX, USER.'], ['WRITE, GLOBALS, LOAD SYX', 'Save; settings; load Trigon sounds.']]),
     S('PLAY', 'Play', 'grey', 'sec10', 'Playing.', [['DOWN, TRANSPOSE, UP, HOLD', 'Shift; hold notes.'], ['GLIDE RATE, GLIDE, UNISON', 'Slide; stacked voices or chord memory.']]),
     S('OUTPUT', 'Output', 'grey', 'sec11', 'The sound on its way out.', [['DISTORTION, VINTAGE, PAN SPREAD', 'Dirt; old-synth drift; stereo.'], ['PGM VOLUME, P WHL RANGE, KEY MODE', 'Level; bend; note priority.']]),
     S('LOW SPLIT', 'Low split', 'yellow', 'sec12', 'A bass line under your chords.', [['ON/OFF, SET', 'On; then play the split key.'], ['SPLIT POINT, OCTAVE, GLIDE, VOLUME', 'Where; -2 to +1; slide; level.'], ['+1 VOICE', 'The bass gets its own voice.']])],
    [{'icon': 'syx', 'title': 'LOAD SYX', 'text': 'Your Trigon-6 .syx programs become yours here. None are included.'}, ZOOM, SIZE, PHONE],
    [{'icon': 'ear', 'warn': True, 'title': 'FDBK + RESONANCE', 'text': 'The feedback screams. Turn down first.'},
     {'icon': 'voices', 'warn': True, 'title': '12 voices', 'text': 'Twice the CPU. ECO in GLOBALS helps.'}, LOST, SAVEIT],
    [{'summary': 'The three filters', 'rows': [['LP1 OTA 4P', 'Smooth, Pro 3 style'], ['LP2 LADDER 4P', 'The Trigon\'s own (2 POLE: softer)'], ['SVF OTA 2P', 'Low-pass through band-pass to high-pass']]}],
    env='adsr', sec_text='Laid out like the Trigon-6. Click a section\'s name to zoom.',
    disclaimer='TREEGONE by swtdr34mz. An independent tribute; Trigon-6 is a product of Sequential, who have nothing to do with this plugin. No Trigon programs included.')

# ================================================================================================ ULIS-DMNA ===
M['ulis-dmna'] = manual('ulis-dmna', 'HERRIN',
    'An 8-voice binaural hybrid synth in the spirit of the UDO DMNO: two four-voice modules, each voice two oscillators with six sisters spread in stereo, a dual-core OTA filter, eight play modes. Formerly ULIS-DMNA.',
    'Hi. I\'m <b>P0TI</b>. This one wears black leather. New name, new seat for everyone. I stayed a knob.',
    [{'no': 'STEP 1', 'title': 'Load it', 'text': 'Put HERRIN on an instrument track. It\'s under the maker <b>swtdr34mz</b>. Old projects with ULIS-DMNA open with it. Headphones help: it\'s binaural.'},
     {'no': 'STEP 2', 'title': 'Pick a sound', 'text': '<kbd>PREV</kbd> / <kbd>NEXT</kbd> beside the encoders. Right-click the display: the full list by bank.', 'img': 'sec5'},
     {'no': 'STEP 3', 'title': 'Try PLAY MODE', 'text': 'Turn the PLAY MODE knob, bottom right: SINGLE, DUAL, SPLIT, ROTATE, CHAOS … The two modules play together in different ways. Teamwork. Not my thing.'}],
    [S('OSC', 'Oscillators', 'blue', 'sec0', 'Two per voice, each with six sisters spread in stereo.', [['OSC 1, OSC 2', 'The wave ring: pick a wave.'], ['TUNE, FINE', 'Pitch.'], ['SYNC', 'Osc 2 synced to osc 1.']]),
     S('MOD', 'Oscillator mod', 'purple', 'sec1', 'How the sisters move.', [['DETUNE', 'Spread of the sisters: from tight to huge.'], ['WAVE / PWM', 'Shape; source: manual, ENV 1 or LFO 1.'], ['PITCH MOD', 'ENV 1, LFO 1 or cross.'], ['OSC 1 BOTH 2', 'Which oscillator the mod moves.']]),
     S('INPUT', 'Filter input', 'grey', 'sec2', 'What goes into the filter.', [['OSC 1', 'How much of osc 1 goes into the filter. Past the middle: O.DRIVE.'], ['OSC 2', 'How much of osc 2 goes into the filter. Past the middle: O.DRIVE.'], ['EXT', 'The audio input into the filter (or ULIS 1 in CASCADE).']]),
     S('VCF', 'Filter', 'orange', 'sec3', 'Dual-core OTA, stereo.', [['CUTOFF, RESONANCE', 'Brightness; whistle.'], ['KEYTRACK', 'Off, half, full.'], ['MODULATION, Δ-CUTOFF', 'Movement; offset between the two cores.'], ['ST, PAR, SER', 'Stereo, parallel, series.']]),
     S('MIXER', 'Mixer', 'grey', 'sec4', 'The two modules, [1] and [2].', [['VOLUME', 'Loudness.'], ['LEVEL, PAN, FX SEND', 'Per module: loudness, place, effects.']]),
     S('CONTROL', 'Control', 'cyan', 'sec5', 'The brain.', [
        ['Display + A-D', 'The page keys pick a menu; A turns pages, B-D change values.'], ['PERF/PATCH, VOICE/VCF, MOD, ARP/SEQ, FX/EQ', 'The menus.'],
        ['[1] [2]', 'Which module the knobs edit. SHIFT: SWAP, COPY.'], ['1-8', 'Performances. SHIFT: banks A-H.'], ['TAP, CLOCK', 'Tempo for arp and delay when the DAW is stopped.']]),
     S('LFO / ENV', 'LFO 1 and envelopes', 'green', 'sec6', 'Faders.', [['LFO 1: RATE, DELAY, shape', 'FREE, ONCE or RST.'], ['ENV 1: A D S', 'Pitch / filter envelope. NORM, INV, LOOP.'], ['ENV 2: A D S', 'The VCA.'], ['SHIFT', 'Shows [H] hold, [R] release, [PHASE].']]),
     S('PLAY', 'Play', 'yellow', 'sec7', 'How it plays.', [['PLAY MODE', 'How the two modules play.'], ['MANUAL, HOLD', 'Init the module; hold notes.'], ['ARP ON / MODE / RANGE', 'The arpeggiator.']])],
    [{'icon': 'ear', 'title': 'Binaural', 'text': 'The sisters spread across stereo. On headphones it\'s all around you. Like my thoughts at 3 am.'}, ZOOM, SIZE, PHONE],
    [{'icon': 'fire', 'warn': True, 'title': 'CHAOS mode', 'text': 'Does what it says.'}, LOST, SAVEIT],
    [{'summary': 'The eight play modes', 'rows': [['SINGLE', 'One module plays'], ['DUAL', 'Both on every key'], ['SPLIT', 'Low keys ULIS 2, high keys ULIS 1'], ['ONE-TWO', 'Notes alternate'], ['ROTATE', 'Voices rotate across both'], ['RANDOM', 'Random module per note'], ['CHAOS', 'Chaos'], ['CASCADE', 'ULIS 1 becomes an oscillator of ULIS 2']]}],
    env='adsr', sec_text='One panel for both modules: the sound runs left to right along the top. Click a section\'s name to zoom.',
    disclaimer='HERRIN by swtdr34mz. Unofficial and independent - not affiliated with UDO Audio; DMNO is their product.')

# ============================================================================================== UNFASSBAR M ===
M['unfassbar-m'] = manual('unfassbar-m', 'UNFASSBAR M',
    'A wavetable synth in the spirit of the Waldorf M, 8 or 16 voices: two wavetable oscillators in CLASSIC (8-bit, stepped) or MODERN mode, a ladder low-pass, a loopable wave envelope, unison and arp.',
    'Hi. I\'m <b>P0TI</b>. Wavetables. A table full of waves. I have a table full of nothing. Let\'s see the waves.',
    [{'no': 'STEP 1', 'title': 'Load it', 'text': 'Put UNFASSBAR M on an instrument track. It\'s under the maker <b>swtdr34mz</b>.'},
     {'no': 'STEP 2', 'title': 'Pick a sound', 'text': 'Turn the big <b>sound</b> knob, or click the display for the list.', 'img': 'sec0'},
     {'no': 'STEP 3', 'title': 'Turn the red knob', 'text': 'Inside the big black ring on OSCILLATOR 1: it moves through the waves. The sound changes shape. Lucky sound.'}],
    [S('SOUND', 'Sound', 'grey', 'sec0', 'Your sounds.', [['sound', 'Step through.'], ['store, compare', 'Save your own; hear the saved version.'], ['faders', 'A page with every parameter as a fader. PANEL goes back.'], ['panic', 'All notes off.']]),
     S('DISPLAY', 'Display', 'cyan', 'sec1', 'Shows the waves as they play.', [['arp … vca', 'Their pages. Press again: next page.'], ['Four knobs below', 'The four values shown.'], ['page, exit', 'Turn pages; back to the sound.'], ['Click', 'The sound list.']]),
     S('OSCILLATOR 1 / 2', 'Oscillators', 'red', 'sec2', 'Two wavetable oscillators.', [['Black ring', 'Picks the wavetable.'], ['Red knob', 'The start wave (61-63: triangle, square, saw).'], ['octave, semitone, detune', 'Pitch.'], ['env amt', 'The wave envelope moves through the table.'], ['modern / sync', 'CLASSIC (8-bit, stepped) or MODERN (smooth); sync in MODERN.']]),
     S('LFO', 'LFOs', 'purple', 'sec4', 'Two wobblers.', [['rate, shape', 'Speed and wave, for each.']]),
     S('MIX', 'Mix', 'blue', 'sec5', 'Who is how loud.', [['osc 1, osc 2, noise', 'Levels.'], ['ring mod', 'Bells (MODERN).']]),
     S('FILTER', 'Analog filter', 'orange', 'sec6', 'A 24 dB ladder with saturation.', [['cutoff, resonance', 'Brightness; whistle.'], ['env amt, velocity, keytrack', 'Movement.']]),
     S('ENVELOPES', 'Envelopes', 'green', 'sec7', 'Four envelopes on eight knobs.', [['select', 'VCF / VCA (two ADSRs), WAVE 1-4, WAVE 5-8 (the 8-point wave envelope), or FREE.'], ['attack decay sustain release', 'For VCF and VCA. Picture below.']]),
     S('VCA', 'VCA', 'green', 'sec8', 'Loudness and glide.', [['env amt, velocity, master, pan', 'Amount; harder = louder; loudness; place.'], ['glide, glide rate', 'Slide.']]),
     S('ARP', 'Arpeggiator', 'yellow', 'sec9', '16 patterns and a chord mode.', [['speed, pattern', 'Speed; pattern.'], ['play, hold', 'On; hold notes.']])],
    [{'icon': 'cc', 'title': 'CC 74', 'text': 'Moves the cutoff around the knob, not away from it.'}, ZOOM, SIZE, PHONE],
    [{'icon': 'ear', 'warn': True, 'title': 'CLASSIC aliasing', 'text': '8-bit, no smoothing: it sizzles on high notes. That\'s the charm. Not everything has to be smooth. I\'m not.'},
     {'icon': 'voices', 'warn': True, 'title': '16 voices', 'text': 'More CPU.'}, LOST, SAVEIT],
    [{'summary': 'CLASSIC vs MODERN', 'rows': [['CLASSIC', '8-bit waves, no anti-aliasing, the table stepped wave by wave, the ASIC bug'], ['MODERN', 'Band-limited, smooth, hard sync and ring mod']]}],
    env='adsr', sec_text='Each blue box is a section. Click its name to zoom.',
    disclaimer='UNFASSBAR M by swtdr34mz. An independent tribute; M is a product of Waldorf, who have nothing to do with this plugin.')

# ================================================================================================== JEIN ===
_JD_TYPES = """<div class="types">
<div class="type"><h4>TYPE 1</h4><div class="flow"><i class="a">A</i><em>→</em><i class="f">filter</i><em>and</em><i class="a">B</i><em>→</em><i class="f">filter</i></div><p class="small">Two separate tones. The normal one.</p></div>
<div class="type"><h4>TYPE 2</h4><div class="flow"><i class="a">A + B</i><em>→</em><i class="f">filter</i><em>→</em><i class="f">filter</i></div><p class="small">Both filters in a row: steeper, darker.</p></div>
<div class="type"><h4>TYPE 3 / 4</h4><div class="flow"><i class="a">A</i><i class="r">× ring</i><i class="a">B</i><em>→</em><i class="f">filters</i></div><p class="small">Ring modulator first: bells, metal, robots.</p></div>
<div class="type"><h4>TYPE 5 / 6</h4><div class="flow"><i class="a">A</i><em>→</em><i class="f">filter</i><i class="r">× ring</i><i class="f">filter</i><em>←</em><i class="a">B</i></div><p class="small">Filters first, then the ring modulator.</p></div></div>"""
# ======================================================================================== OBERBÜRGERMEISTER ===
M['oberbuergermeister'] = manual('oberbuergermeister', 'OBERBÜRGERMEISTER',
    'A 6 or 12-voice polysynth in the spirit of the Sequential OB-6: two shape-morphing VCOs, the SEM-style state-variable filter, X-MOD, aftertouch and LFO routing, two effect slots, VINTAGE.',
    'Hi. I\'m <b>P0TI</b>. This one is the OB. In Swabia that also means the mayor. Big chain, big office. I got a small cap.',
    [{'no': 'STEP 1', 'title': 'Load it', 'text': 'Put OBERBÜRGERMEISTER on an instrument track. It\'s under the maker <b>swtdr34mz</b>. No keys on the panel: play it from your keyboard or the DAW.'},
     {'no': 'STEP 2', 'title': 'Pick a sound', 'text': 'The number keys 0-9 at the bottom, or click the display on the right for the list. Three SIGNATURE sounds to learn from.', 'img': 'bottom'},
     {'no': 'STEP 3', 'title': 'Turn FREQUENCY', 'text': 'In the FILTER. Then MODE below it: low-pass, notch, high-pass. That filter is the whole point.'}],
    [S('EFFECTS', 'Effects', 'teal', 'sec0', 'Top left, after VOLUME. Two slots, A then B. EFFECT picks which one the knobs edit; the digits show both types and the chosen one\'s two values.', [
        ['TYPE', 'BBD, digital delay, chorus, two flangers, three phasers, ring mod; B: hall, room, plate, spring.'],
        ['MIX, 1, 2', 'Dry to wet; the two parameters depend on the type.'], ['CLK SYNC', 'Delays in time.'], ['ON/OFF', 'All effects on or off.']]),
     S('CLOCK', 'Clock', 'red', 'sec1', 'Tempo for arp, sequencer, LFO and delays.', [['TAP TEMPO, BPM', 'Click it in, or turn it.'], ['VALUE', 'Note length: half to 32nd, dotted, swing, triplets.']]),
     S('ARP', 'Arpeggiator and sequencer', 'yellow', 'sec2', 'Hold a chord, it plays the notes one by one. SEQUENCER beside it.', [
        ['ON/OFF, OCTAVES, MODE', 'On; how far (the three LEDs); which order.'], ['RECORD, PLAY', 'Up to 64 steps. PROGRAM = rest, WRITE = tie while recording.']]),
     S('LFO', 'The LFO', 'purple', 'sec3', 'One slow wobble for all voices, with buttons for where it goes. Press more than one.', [
        ['FREQUENCY, SHAPE', 'Speed and wave (sine, saw, reverse saw, square, random). Random at full speed: noise.'],
        ['LFO SYNC, AMOUNT', 'In time with the tempo; how much without the wheel. The mod wheel adds to it.'],
        ['VCO 1 … F MODE', 'Where it goes. PW: 1, 2, both.']]),
     S('X-MOD', 'X-MOD', 'purple', 'sec4', 'The OB-6\'s secret: the filter envelope and VCO 2 bend other things. Fast.', [
        ['FILTER ENV, VCO 2', 'The two sources, both ways.'],
        ['VCO 1, SHAPE 1, PW 1', 'On VCO 1: FM, its wave. With SYNC: the classic sweep.'], ['F FREQ, F MODE, NORM-BP', 'On the filter. At audio speed: growl.']]),
     S('AFTERTOUCH', 'Aftertouch', 'purple', 'sec5', 'Press a held key harder.', [['AMOUNT', 'How much, both ways.'], ['VCO 1 … F MODE', 'Where the pressure goes.']]),
     S('MISC', 'Misc parameters', 'grey', 'sec6', 'The odds and ends, as on the OB-6 desktop.', [
        ['DETUNE', 'Drift, and the unison stack\'s spread.'], ['PAN SPREAD', 'Every other voice left or right.'],
        ['WHL RANGE, KEY MODE', 'The bend\'s range (2, 5, 7, 12); unison\'s note priority.'], ['VOICES', '6 or 12.'],
        ['VINTAGE', 'Every voice a bit different, for good. Like old hardware.'], ['PRGM VOL', 'The program\'s level. VOLUME top left: the plugin\'s.'],
        ['VCM', 'Each of the twelve voices its own small character: a few cents off, a filter a shade brighter or darker. Like real voice cards. 0 = all the same. In the PROGRAM menu and in STUDIO.'],
        ['FINISH', 'A hint of a good mixing desk at the end, with an exciter that listens: a bass gets its overtones, chords stay clean. On by default; off in the PROGRAM menu or STUDIO.']]),
     S('VCO 1', 'VCO 1', 'blue', 'sec7', 'Where the sound starts.', [
        ['FREQUENCY', 'In semitones. 0 in the middle.'], ['SYNC', 'VCO 1 restarts with VCO 2: the hard, ripping sound.'],
        ['SHAPE', 'Saw into pulse. Smoothly.'], ['PULSE WIDTH', 'Square in the middle, thin pulse at both ends.']]),
     S('VCO 2', 'VCO 2', 'blue', 'sec8', 'The second one.', [
        ['FREQUENCY, DETUNE', 'Semitones; a little off. Fat.'], ['SHAPE', 'Triangle into saw into pulse.'], ['PULSE WIDTH', 'As on VCO 1.'],
        ['LOW FREQ, KEYBOARD', 'VCO 2 as a slow LFO for X-MOD; VCO 2 ignores the keys.']]),
     S('MIXER', 'The mixer', 'blue', 'sec9', 'Who is how loud.', [['VCO 1, VCO 2', 'Levels.'], ['SUB OCTAVE', 'A square one octave under VCO 1.'], ['NOISE', 'White noise.']]),
     S('FILTER', 'The filter', 'orange', 'sec10', 'The SEM filter: 12 dB, smooth, it rings but never whistles on its own.', [
        ['FREQUENCY', 'Bright or dark.'], ['RESONANCE', 'The ring.'], ['MODE', 'LP, NOTCH, HP on one knob. In between too.'],
        ['BP', 'Band-pass instead.'], ['TRACK', 'Off, HALF, FULL: high notes open the filter.']]),
     S('ENVELOPES', 'The envelopes', 'green', 'sec11', 'FILTER on top, LOUDNESS below.', [
        ['ATTACK DECAY SUSTAIN RELEASE', 'The usual four. Picture below.'], ['AMOUNT', 'Filter: up or down (it goes both ways). Loudness: how loud.'],
        ['VELOCITY', 'Play harder, it does more.']]),
     S('BOTTOM', 'The bottom strip', 'grey', 'bottom', 'Play and programs.', [
        ['TRANSPOSE', 'Shift the keyboard.'], ['HOLD', 'Notes keep playing.'],
        ['RATE, PORTAMENTO', 'Notes slide. Its mode is in the program menu.'], ['UNISON', 'All voices on one note (hold a chord first: chord memory).'],
        ['LOW SPLIT', 'Keys under C3 one or two octaves lower.'],
        ['BANK, TENS, 0-9', 'Factory or yours; the next ten; the program.'], ['WRITE, GLOBALS, PROGRAM', 'Save; the plugin\'s settings; the program\'s own (portamento mode, unison, bend, split point, MPE).'],
        ['The display, SELECT, VALUE', 'Name, values, the menus. Click it for the list.']])],
    [{'icon': 'voices', 'title': '12 voices', 'text': 'The OB-6 has six. Here VOICES switches to twelve. Two OB-6es for the price of zero.'},
     {'icon': 'hide', 'title': 'STUDIO', 'text': 'Button on the bottom strip, left of PHONE. Every control on one glowing screen, the hidden ones too: drag the filter curve and the envelopes. PANEL takes you back.'}, ZOOM, SIZE, PHONE],
    [{'icon': 'ear', 'warn': True, 'title': 'X-MOD + RESONANCE + DISTORTION', 'text': 'All up: it screams. There is a limiter. Your neighbours have none.'},
     {'icon': 'voices', 'warn': True, 'title': 'UNISON with 12 voices', 'text': 'Twelve voices on one key, 24 oscillators. Bass for days. CPU too.'}, LOST, SAVEIT],
    [{'summary': 'The effects', 'rows': [['A and B', 'bbd, ddL, CHO, FL1, FL2, PH1, PH2, PH3, Rin'], ['B only', 'HAL, rOO, PLA, SPr'], ['Rin', 'Parameter 2 up: follows the lowest key'], ['Distortion', 'In the program menu: before the effects']]},
     {'summary': 'The program menu', 'rows': [['Portamento mode', 'Fixed rate or time; A: only legato'], ['Unison', 'Voices 1-12, key mode, retrigger'], ['Pitch bend', 'Its range'], ['Low split point', 'C3 to start']]}],
    env='adsr', sec_text='Laid out as the OB-6 desktop: effects, clock and arp on top; LFO, X-MOD and aftertouch below; then the voice. Click a section\'s name to zoom.',
    disclaimer='OBERBÜRGERMEISTER by swtdr34mz. An independent tribute; the OB-6 is a product of Sequential, who have nothing to do with this plugin. No Sequential or Oberheim sounds included.')

def _jd_pages():
    pages, cur = {}, None
    for line in open('/tmp/man/jd/pages.txt'):
        line = line.rstrip('\n')
        if line.startswith('== '):
            cur = line[3:]; pages[cur] = []
        elif line.strip().startswith('[') and not line.strip().startswith('[]'):
            t, *items = line.strip().split(' | ')
            pages[cur].append([t[1:-1], ', '.join(i.title() for i in items)])
    return pages
_jp = _jd_pages()
_jw = json.load(open('/tmp/man/waves.json'))
M['jd-nein'] = manual('jd-nein', 'JEIN',
    'A 24-voice synth in the spirit of the Roland JD-990. Four synths in every sound, 89 waves, shiny effects. Free.',
    'Hi. I\'m <b>P0TI</b>. A knob. I\'ve explained 30 synths this week and played none of them. No hands, you see. Anyway. Let\'s get this over with.',
    [{'no': 'STEP 1', 'title': 'Load it', 'text': 'Put JEIN on an instrument track in your DAW. It\'s under the maker <b>swtdr34mz</b>.'},
     {'no': 'STEP 2', 'title': 'Pick a sound', 'text': 'Turn the big <b>VALUE</b> wheel, press <kbd>INC</kbd> / <kbd>DEC</kbd>, or click the green display for a list by category.', 'img': 'lcd_PLAY'},
     {'no': 'STEP 3', 'title': 'Play', 'text': 'Play your keyboard. Then grab the <b>CUTOFF</b> slider in the orange TVF section. That\'s it. You\'re a synth player now. Some of us never will be.'}],
    [S('WG', 'The wave generator', 'teal', 'sec0', 'Where the sound starts.', [['WAVEFORM', 'Pick one of 89 waves. The display shows its name.'], ['COARSE', 'Tune in semitones.'], ['FINE', 'Tune in cents. A little detune = instant 90s.'], ['RANDOM', 'Every note a bit out of tune. Like a real old synth.'], ['LFO 1 / LFO 2', 'Vibrato: how much each LFO wobbles the pitch.']]),
     S('PITCH ENV', 'The pitch envelope', 'teal', 'sec1', 'Bends the pitch at the start of a note. Laser zaps and brass "blaat".', [['DEPTH', 'How far it bends (up or down).'], ['L0 T1 L1 T2 LS T3 L3', 'The shape: levels and times. See the envelope picture below.']]),
     S('TVF', 'The filter', 'orange', 'sec2', 'Makes it bright or dark. The most fun slider is here.', [['LPF / BPF / HPF', 'Low pass (warm), band pass (nasal), high pass (thin).'], ['CUTOFF', 'Bright or dark. Move it while you play.'], ['RESO', 'Adds a whistle at the cutoff. Pushed hard, it bites.'], ['KEY F', 'High notes get brighter.'], ['ENV', 'How much the filter envelope opens the filter.'], ['E-VELO', 'Hit harder = brighter.'], ['LFO', 'LFO 1 wobbles the filter (wah).']]),
     S('TVF ENV', 'The filter envelope', 'orange', 'sec3', 'Opens and closes the filter over time.', [['T1 L1 T2 L2 T3 LS T4 L4', 'Times and levels, the JD way. Picture below.']]),
     S('TVA', 'The amplifier', 'green', 'sec4', 'Volume and stereo.', [['LEVEL', 'Loudness of this tone.'], ['VELO', 'Hit harder = louder.'], ['PAN', 'Left or right.'], ['LFO', 'LFO 1 wobbles the volume (tremolo).']]),
     S('TVA ENV', 'The volume envelope', 'green', 'sec5', 'Soft fade-in for pads, short for plucks.', [['T1 L1 T2 L2 T3 LS T4', 'T1 = attack. LS = the level while you hold the key. T4 = release.']]),
     S('LFO 1 / 2', 'The wobblers', 'purple', 'sec6', 'Slow movement: vibrato, wah, tremolo.', [['TRI … CHS', 'The LED shows the shape. WAVE steps through them.'], ['RATE', 'Speed.'], ['DELAY', 'Waits before it starts.'], ['FADE', 'Fades in slowly.']]),
     S('EFX', 'The effects', 'red', 'sec8', 'The JD\'s famous shine. ON switches each one.', [['DIST', 'Drive of the distortion.'], ['PHASER', 'Phaser mix.'], ['CHORUS', 'Chorus level. Instant width.'], ['DELAY', 'Echo level.'], ['REVERB', 'Room level.']]),
     S('COMMON', 'The whole patch', 'grey', 'sec9', 'Works on all four tones at once.', [['LEVEL', 'Patch volume.'], ['PORTA', 'Glide time. ON switches it.'], ['ANALOG', 'Analog feel: slow drift, like a warm old synth.']])],
    [{'icon': 'hide', 'title': 'PALETTE', 'text': 'Button on the rack. Hides the sliders: the window is just the rack, small next to your DAW.'}, ZOOM, SIZE, PHONE],
    [{'icon': 'fire', 'warn': True, 'title': 'RESO + FUZZ DIST', 'text': 'At full: very loud, very fun. Turn your speakers down first.'},
     {'icon': 'ear', 'warn': True, 'title': 'Four tones at full level', 'text': 'Four synths add up. If it clips, lower LEVEL in COMMON.'},
     {'icon': 'hand', 'title': 'Lost? Press PLAY', 'text': 'It always takes you back to the patch name. I wish something did that for me.'}, SAVEIT],
    [{'summary': 'Every display page: EDIT (%d)' % len(_jp['EDIT']), 'rows': _jp['EDIT']},
     {'summary': 'Every display page: COMMON (%d)' % len(_jp['COMMON']), 'rows': _jp['COMMON']},
     {'summary': 'Every display page: EFX (%d)' % len(_jp['EFX']), 'rows': _jp['EFX']},
     {'summary': 'All 89 waves (no samples: each one built from a recipe)', 'list': [[g.capitalize(), ws] for g, ws in _jw]},
     {'summary': 'Tone delay, velocity, key range, control', 'rows': [['TONE DELAY', 'NORMAL, HOLD, K-OFF N, K-OFF D, PLAYMATE: a tone can start late, or only when you let go of a key.'], ['VELO RANGE', 'A tone plays only for soft (LOW) or hard (HIGH) notes, with a fade between: velocity layers.'], ['KEY RANGE', 'A tone plays only between two keys: splits.'], ['VELOCITY CURVE', '1 to 7: how your playing strength turns into velocity.'], ['CONTROL 1 / 2', 'Two sources (mod wheel, aftertouch, expression, breath, pitch bend, foot) each move four things per tone.'], ['FXM, SYNC', 'FXM roughens a wave. SYNC SLAVE syncs a tone to the SYNC MASTER set in SOLO.'], ['SOLO, PORTAMENTO', 'One note at a time, with legato and glide.']]}],
    concept={'nav': 'Four tones', 'title': 'One sound = four synths', 'text': 'Every patch has four <b>tones</b>: A, B, C and D. Each tone is a complete synth with its own wave, filter and volume. Stack them and you get the huge JD sound.',
             'cards': [{'l': 'A', 'small': 'e.g. strings', 'c': C['teal']}, {'l': 'B', 'small': 'e.g. a violin', 'c': C['orange']}, {'l': 'C', 'small': 'e.g. a cello', 'c': C['green']}, {'l': 'D', 'small': 'e.g. a saw', 'c': C['purple']}],
             'signs': [{'icon': 'hand', 'title': 'TONE SELECT A-D', 'text': 'Which tone the sliders change. The lit one.'}, {'icon': 'ear', 'title': 'TONE SW A-D', 'text': 'Switches a tone on or off. Great for hearing what each one does.'}],
             'say': 'Four synths in one sound. I can\'t play even one. Tip: switch three off with <b>TONE SW</b>, then you hear what each does. I\'ll just imagine it.'},
    env='jd', sec_text='Below the rack is the <b>palette</b>: every important control as a slider, in coloured groups. They change the tone you picked with TONE SELECT.',
    more=[{'type': 'imgtext', 'id': 'display', 'nav': 'The display', 'title': 'The display (for the curious)', 'img': 'lcd_EDIT_tvf',
           'text': 'The sliders are the quick way. The green display has <b>everything</b>, like on the real JD-990.',
           'signs': [{'icon': 'list', 'title': 'EDIT / COMMON / EFX', 'text': 'One tone in detail / the whole patch / the effects.'}, {'icon': 'arrows', 'title': 'PAGE &lt; &gt;', 'text': 'Next or previous page.'}, {'icon': 'updown', 'title': 'CURSOR', 'text': 'Picks a line. Then turn VALUE.'}, {'icon': 'drag', 'title': 'Or just drag', 'text': 'Click a line in the display and drag. Mouse wheel works too.'}],
           'say': 'Lost? Press <b>PLAY</b>. It always takes you back. I wish something did that for me.'},
          {'type': 'html', 'id': 'effects', 'nav': 'Effects', 'title': 'Effects and STRUCTURE',
           'text': 'Two effect groups, like the JD-990: <b>A</b> (distortion with 7 types, phaser, a 6-band spectrum, enhancer, in any of 24 orders) and <b>B</b> (chorus, a three-tap delay, reverb with ten types, in 6 orders). <b>DRY/FX A : FX B</b> balances them. And in <b>COMMON</b>, A&amp;B and C&amp;D can team up:',
           'html': _JD_TYPES}],
    save={'signs': [{'icon': 'save', 'title': 'WRITE', 'text': 'Give it a name, press Enter. It goes to <b>Documents / JEIN / Patches</b> and shows up after the factory sounds.'}]},
    disclaimer='JEIN by swtdr34mz. An independent tribute; JD-990 is a product of Roland, who have nothing to do with this plugin.')

# ================================================================================================== C0PYC4T ===
M['c0pyc4t'] = manual('c0pyc4t', 'C0PYC4T',
    'A synth profiler from SWTD AUDIO: it plays your hardware synth through a test plan by MIDI, records it, measures filter, envelopes, LFO and tuning, and packs it all into one ZIP to send.',
    'Hi. I\'m <b>P0TI</b>. This one doesn\'t make sound. It <b>listens</b>. It plays your synth for you, writes down everything it hears and packs it into a ZIP. Finally someone measures something other than me.',
    [{'no': 'STEP 1', 'title': 'Load it', 'text': 'Put C0PYC4T on the <b>audio track</b> your synth comes in on (input monitoring on). MIDI goes to the synth through the DAW, or straight to a port: <b>MIDI OUT</b>.'},
     {'no': 'STEP 2', 'title': 'Pick your synth', 'text': 'The bar on top: PROPHET REV2, SEQUENTIAL TAKE 5, a drum machine, or GENERIC CC. Anything missing: <b>LEARN ALL</b>.', 'img': 'sec0'},
     {'no': 'STEP 3', 'title': 'CHECK, then START', 'text': '<b>CHECK</b> plays one note: aim for -12 to -6 dB. Then <b>START</b>. At the end the ZIP is made by itself. Send it on the Discord.'}],
    [S('SYNTH', 'The synth', 'orange', 'sec0', 'Who gets measured and how C0PYC4T reaches it.', [
        ['SYNTH NAME', 'Its name in the package. Which one, if you have two.'], ['MIDI OUT', 'Through the DAW, or straight to a MIDI port (SysEx and timing work best there).'],
        ['CHANNEL', 'The synth\'s MIDI channel.'], ['MIDI IN', 'Where the synth\'s own knobs come in, for LEARN.'],
        ['NOTES', 'What to set on the synth first (its global MIDI settings).'], ['LOAD', 'Another device, or a device file a friend sent you.'],
        ['PRESETS', 'The synth\'s own patches as they are: notes, velocities and chords, and their SysEx if the synth sends it.'],
        ['WAVE', 'The oscillator\'s wave switch. Waves... in its menu names them.'], ['NOISE', 'The noise level (the filter is also measured on noise).'],
        ['CUTOFF', 'The filter\'s cutoff. The one thing C0PYC4T really needs.'], ['RESONANCE', 'The filter\'s resonance.'], ['KEY TRACK', 'How much the cutoff follows the keys.'],
        ['FILTER ENV AMOUNT', 'How far the filter envelope opens the filter.'], ['FILTER ATTACK', 'The filter envelope\'s attack.'], ['FILTER DECAY', 'The filter envelope\'s decay.'],
        ['FILTER SUSTAIN', 'The filter envelope\'s sustain.'], ['FILTER RELEASE', 'The filter envelope\'s release.'], ['AMP ATTACK', 'How fast the volume rises.'],
        ['AMP DECAY', 'How fast it falls to sustain.'], ['AMP SUSTAIN', 'The volume while a key is held.'], ['AMP RELEASE', 'How long it rings after the key.'],
        ['LFO RATE', 'The LFO\'s speed (it wobbles the pitch for the test).'], ['LFO AMOUNT', 'How much the LFO wobbles.'], ['DRIVE', 'Overdrive or distortion, if the synth has it.'],
        ['REST', 'Where the knob rests between tests. Mouse wheel changes it.'], ['LEARN', 'Click, then turn that knob on the synth all the way down and up.'],
        ['MAP CHECK', 'Before a run: a clean rest note, then every knob at both ends. Tells you what does not reach the synth, and what to do.'],
        ['LEARN ALL', 'Every knob in turn: turn it on the synth, C0PYC4T writes it down and moves on. Then SAVE.']]),
     S('TESTS', 'The tests', 'teal', 'sec1', 'Which tests run. A red LED: the synth lacks what that test needs.', [
        ['WAVES', 'Every wave at six notes: tuning and harmonics.'], ['FILTER', 'The cutoff in steps, at several resonances, on a saw and on noise.'],
        ['SWEEP', 'The cutoff turned slowly from closed to open while a note plays.'], ['KEY TRACK', 'The filter at low and high notes.'],
        ['FILTER ENV', 'The filter envelope\'s attack and decay times.'], ['AMP ENV', 'Attack, decay and release times, knob by knob.'],
        ['LFO', 'The LFO\'s real speed at every knob position.'], ['VELOCITY', 'One note, soft to hard.'], ['DRIFT', 'The same note again and again: how much it wanders.'],
        ['DRIVE', 'The drive knob in steps.'], ['DETAIL', 'QUICK, NORMAL or FINE: how many steps. The time it takes is on the right.'],
        ['HOLD, SETTLE', 'Longer or shorter notes; the wait after each setting, before the note.'], ['MAX TAIL', 'The longest it waits for a slow envelope to finish.']]),
     S('INPUT', 'The input', 'green', 'sec2', 'What C0PYC4T hears.', [
        ['LEVEL', 'The synth\'s level. Best between -12 and -6 dB.'], ['LEVEL CHECK', 'One note: loud enough, and in tune'], ['FLOOR', 'The noise floor, and the peak now.'],
        ['MONITOR', 'Hear the synth through C0PYC4T, or not.'], ['CLIP', 'Lights when it was too loud.']]),
     S('RUN', 'The run', 'purple', 'sec3', 'Start, watch, send.', [
        ['SCREEN', 'LIVE: the input and the last result. CURVES: what was measured so far. STEPS: the plan.'], ['PROGRESS', 'The step, how far, how long is left.'],
        ['START', 'Plays the whole plan.'], ['PAUSE', 'Waits after the step.'], ['SKIP', 'Leaves this step out.'], ['STOP', 'Stops. The finished steps are packed anyway.'],
        ['GO', 'After you turned a knob by hand.'], ['PACK', 'Makes the ZIP again.'], ['FOLDER', 'Shows the ZIP.'], ['LAST PACKAGE', 'The last ZIP. Click: show it.']])],
    [{'icon': 'list', 'title': 'The package', 'text': 'A folder and a ZIP in <b>Documents / SWTD AUDIO / C0PYC4T</b>: every recording, <b>profile.json</b> with every number, <b>report.html</b> with the curves.'},
     {'icon': 'hand', 'title': 'BY HAND', 'text': 'A knob the synth can\'t get by MIDI: set it to BY HAND. C0PYC4T says what to turn, you press GO (or on your phone).'},
     {'icon': 'list', 'title': 'PRESETS', 'text': 'The synth\'s own patches, untouched: each as single notes, two velocities and chords. With SysEx dump the patch data lands in <b>sysex/</b> in the ZIP. Then its plugin can get them too.'},
     {'icon': 'save', 'title': 'SAVE your device', 'text': 'After LEARN: SAVE in the bar. Send the .c0pyc4t file to a friend with the same synth.'}, PHONE, ZOOM, SIZE],
    [{'icon': 'ear', 'warn': True, 'title': 'Resonance at full', 'text': 'The filter test turns resonance all the way up. It screams. Turn your speakers down. Or MONITOR off.'},
     {'icon': 'eye', 'warn': True, 'title': 'Effects off', 'text': 'Reverb, delay, chorus on the synth: off. They\'d be measured too. As part of the synth. Awkward.'},
     {'icon': 'clock', 'title': 'Let it run', 'text': 'NORMAL takes about ten minutes. Don\'t touch the synth. I know. Hard. I\'m a knob, I know.'}],
    [{'summary': 'What gets measured', 'rows': [['Filter', 'The cutoff in Hz for every knob position and resonance; the resonance peak'], ['Envelopes', 'Attack (start to 90 %), decay and release (to 60 dB) in ms'], ['LFO', 'Its rate in Hz'], ['Pitch', 'Every note\'s tuning in cents, its harmonics'], ['Level', 'Peak, level, the noise floor, how late the sound starts']]},
     {'summary': 'Your own synth', 'rows': [['1', 'GENERIC CC, or the closest device'], ['2', 'Every row: LEARN, CC, NRPN or BY HAND (the synth\'s manual has the numbers)'], ['3', 'SAVE, then START']]}],
    concept={'nav': 'How it works', 'title': 'MIDI out, audio in', 'text': 'C0PYC4T sends the synth a setting and a note, records what comes back, and does it again. Hundreds of times. Then it packs everything.',
             'cards': [{'l': 'MIDI', 'small': 'to the synth', 'c': C['orange']}, {'l': 'SYNTH', 'small': 'plays', 'c': C['teal']}, {'l': 'AUDIO', 'small': 'back in', 'c': C['green']}, {'l': 'ZIP', 'small': 'to send', 'c': C['purple']}],
             'say': 'It does the boring part a few hundred times. I\'d have quit after three.'},
    more=[{'type': 'strip', 'id': 'steps', 'nav': 'Step by step', 'title': 'Step by step: your first measurement',
           'sayr': 'Never done this before? Good. Neither have I. Follow the steps, one by one. I\'ll count.',
           'panels': [
        {'no': '1', 'title': 'Cables', 'text': 'The synth\'s <b>USB</b> into the computer (that\'s the MIDI). Its <b>audio out</b> into an input of your audio interface. One cable is enough: mono.'},
        {'no': '2', 'title': 'On the synth', 'text': 'Load an <b>INIT</b> (basic) program. Effects off. In its global MIDI settings: a <b>MIDI channel</b> you remember, and <b>parameter receive</b> on (CC or NRPN, as C0PYC4T\'s <b>NOTES</b> say for your synth).'},
        {'no': '3', 'title': 'An audio track', 'text': 'In your DAW: an <b>audio</b> track (not an instrument track), its <b>input</b> = the interface input the synth is in. <b>Monitoring on</b>. Put C0PYC4T on it as an insert effect.'},
        {'no': '4', 'title': 'Cubase', 'text': 'Audio track, Inspector: <b>Input Routing</b> = the synth\'s input. Click the <b>speaker</b> icon (monitor). Studio Setup, MIDI Port Setup: untick the synth\'s output there, so C0PYC4T can use it.'},
        {'no': '5', 'title': 'FL Studio', 'text': 'No audio tracks here: a <b>Mixer insert</b>. Top right of the mixer: the input = the synth\'s input. C0PYC4T into one of its slots. Options, MIDI settings: the synth\'s <b>output not enabled</b>.'},
        {'no': '6', 'title': 'Ableton Live', 'text': 'An audio track, <b>Audio From</b> = your interface, the synth\'s input. <b>Monitor: In</b>. C0PYC4T on the track.'},
        {'no': '7', 'title': 'Your synth in C0PYC4T', 'text': 'The menu on top: your synth (or GENERIC CC / GENERIC DRUMS). <b>MIDI OUT</b>: your synth, and its <b>CHANNEL</b>. Click the tape and type its name.', 'img': 'sec0'},
        {'no': '8', 'title': 'CHECK', 'text': '<b>CHECK</b> plays one note. Turn the interface\'s gain until it says <b>BEST</b>: -12 to -6 dB. Nothing? See \'Something wrong?\' below.', 'img': 'sec2'},
        {'no': '9', 'title': 'MAP CHECK, then QUICK', 'text': '<b>MAP CHECK</b> (above the map): a minute or two, then a list. All OK? <b>DETAIL</b> on QUICK, <b>START</b>. Something to look at? Do what the list says (mostly: LEARN that knob), then MAP CHECK again.', 'img': 'sec1'},
        {'no': '10', 'title': 'Then FINE', 'text': 'All good? DETAIL on <b>FINE</b>, START again. This one is the one I need. Make a coffee. A long one.'},
        {'no': '11', 'title': 'Drum machines', 'text': 'Knobs without MIDI: C0PYC4T says <i>Turn KICK DECAY to 50 %</i>. You turn it, press <b>GO</b>. Too many? Switch KNOBS off: the rest runs alone.'},
        {'no': '12', 'title': 'Factory sounds: PRESETS', 'text': '<b>PRESETS</b> (next to LOAD) records the synth\'s own patches, as they are: low and middle notes, soft and hard, three chords. Choose the bank <b>on the synth</b>, then FIRST (0 = the first) and HOW MANY. About 40 s a patch. Prophet Rev2, Prophet 6, Trigon-6: set <b>SysEx dump</b> too (MIDI OUT and MIDI IN on ports, SysEx receive on the synth): then the patches\' own settings come along.', 'img': 'sec0'},
        {'no': '13', 'title': 'Send it', 'text': 'At the end: <b>FOLDER</b> shows the ZIP. Post it in <a href="https://discord.com/channels/1575084208001523804/1577923243879432233">#synth-recordings</a> on the Discord, with the synth\'s name. You get the <b>C0NTR1BUT0R</b> role.'}]},
          {'type': 'signs', 'id': 'help', 'nav': 'Something wrong?', 'title': 'Something wrong?',
           'say': 'It happened to the very first user. Every one of these. So: you\'re in good company.',
           'signs': [
        {'icon': 'ear', 'warn': True, 'title': 'No level at CHECK', 'text': 'The synth is heard, the meter stays dark: the audio goes around C0PYC4T. Track input, monitoring on (Cubase: the speaker icon), interface direct monitoring off.'},
        {'icon': 'hand', 'warn': True, 'title': 'The sound never changes', 'text': 'The synth takes no settings: <b>parameter receive</b> on the synth (CC / NRPN), the same <b>MIDI channel</b>, and the DAW not holding the synth\'s MIDI port.'},
        {'icon': 'fire', 'warn': True, 'title': 'Noise, vibrato, a filter that stays open', 'text': 'A wrong number in the device. <b>MAP CHECK</b> finds which one. Or <b>LEARN ALL</b>: turn each knob on the synth once, C0PYC4T writes them down. Then SAVE and send me the file.'},
        {'icon': 'clock', 'title': 'Too quiet or clipping', 'text': 'CHECK again and turn the interface\'s gain: BEST is -12 to -6 dB. A ZIP made too quiet is no use: do it again.'},
        {'icon': 'list', 'title': 'Stuck?', 'text': 'Ask on the <a href="https://discord.gg/38wPnGZb7">Discord</a>: a screenshot of C0PYC4T and which DAW. I\'m a knob. Humans answer there.'}]}],
    env=None, sec_text='Four sections, left to right: the synth, the tests, the input, the run.',
    disclaimer='C0PYC4T by swtdr34mz (SWTD AUDIO). Not affiliated with any synth maker; Prophet Rev2 is a product of Sequential.')

# ===================================================================================================== H4ND ===
M['h4nd'] = manual('h4nd', 'H4ND LINK',
    'H4ND turns your webcam into a theremin for every synth: hand height is the filter, distance the volume, the side picks the chord, your fingers play it, a fist freezes it. H4ND LINK brings your hands into the DAW.',
    'Hi. I\'m <b>P0TI</b>. A knob. You know my thing: <b>no hands</b>. And now this. A plugin that is <b>only</b> hands. Yours. Waving at a webcam. I\'m fine. Totally fine. Let\'s go.',
    [{'no': 'STEP 1', 'title': 'Load it', 'text': 'Put <b>H4ND LINK</b> on an instrument or MIDI track (maker <b>SWTD AUDIO</b>). It makes no sound itself: route its MIDI to your synth, or pick a port in <b>MIDI TO</b>.'},
     {'no': 'STEP 2', 'title': 'Open the app', 'text': 'Click <b>OPEN H4ND</b>. The app opens in Chrome or Edge: <b>START CAMERA</b>. The LINK lamp lights up by itself.', 'img': 'sec0'},
     {'no': 'STEP 3', 'title': 'Wave', 'text': 'Open hand: a chord. Up: brighter. Nearer: louder. Fist: <b>FREEZE</b>. You\'re a theremin player now. I\'m happy for you. Really.'}],
    [S('SENSOR', 'The sensor', 'cyan', 'sec0', 'Your hands as the app sees them, live. If it\'s empty, the app isn\'t open.', [
        ['SENSOR', 'Your hands as the H4ND app sees them, live. The line: the height and its CC.'],
        ['LINK', 'Whether the H4ND app is linked, how many pictures a second, which track.'],
        ['OPEN H4ND', 'Opens the H4ND app in your browser. START CAMERA there and this lights up.']]),
     S('HEIGHT', 'Height', 'pink', 'sec1', 'How high your hand is moves one CC. Cutoff, to start with.', [
        ['HEIGHT CC', 'What the hand\'s height moves. Click: cutoff, volume or any CC.'],
        ['HEIGHT ON', 'The height sends its CC, or not.'],
        ['LOW', 'The CC\'s value with the hand down low.'], ['HIGH', 'The CC\'s value with the hand up high.'],
        ['INVERT', 'Turns it round: up is less, near is less.']]),
     S('DISTANCE', 'Distance', 'purple', 'sec2', 'How near your hand is to the camera moves another CC. Volume, to start with.', [
        ['DISTANCE CC', 'What the distance moves. Nearer is more.'], ['DISTANCE ON', 'The distance sends its CC, or not.'],
        ['FAR', 'The CC\'s value with the hand far away.'], ['NEAR', 'The CC\'s value with the hand near the camera.']]),
     S('CHORD', 'The chord', 'teal', 'sec3', 'The side of your hand picks the root on the scale, your fingers build the chord on it.', [
        ['CHORD', 'The chord playing now, and its notes.'],
        ['SCALE', 'Which notes the hand plays. Click the arrows, or the name for the list.'],
        ['KEY', 'The scale\'s root note.'], ['OCTAVE', 'The octave the lowest root starts in.'],
        ['RANGE', 'How many octaves the hand\'s side covers, left to right.'],
        ['VELOCITY', 'How hard the notes play, when it is fixed.'],
        ['VELOCITY FROM', 'FIXED: always the same. DISTANCE: nearer plays harder.'],
        ['CHORDS', 'Chords from the fingers, or only the CCs.']]),
     S('FREEZE', 'Freeze', 'blue', 'sec4', 'Make a fist and everything stays as it is. Even when your hand leaves. Very theatrical.', [
        ['FREEZE', 'Everything stays as it is: the chord rings, the CCs hold. Click it, or make a fist.'],
        ['FIST', 'What a fist does. OFF: silence. HOLD: frozen while closed. LATCH: one fist on, the next off.']]),
     S('HANDS', 'Hands', 'green', 'sec5', 'Which hand plays, and what the other one does.', [
        ['PLAYS', 'Which hand plays: the first one seen, or always the left or the right. The other is hand 2.'],
        ['HAND 2', 'The other hand moves two more CCs, or nothing.'],
        ['HAND 2 HEIGHT', 'What hand 2\'s height moves.'], ['HAND 2 SIDE', 'What hand 2\'s side moves, left to right.'],
        ['SEEN', 'Which hands the app sees right now.']]),
     S('OUTPUT', 'Output', 'orange', 'sec6', 'Where the MIDI goes, and how smooth.', [
        ['SMOOTH', 'How softly the CCs follow the hand. 0: at once, every jitter.'],
        ['CHANNEL', 'The MIDI channel H4ND LINK plays on.'],
        ['MIDI TO', 'Through the DAW (route this track\'s MIDI to your synth), or straight to a MIDI port.'],
        ['PANIC', 'All notes off.'], ['MIDI MONITOR', 'The last MIDI H4ND LINK sent, newest on top.']])],
    [{'icon': 'eye', 'title': 'The app on its own', 'text': 'No DAW? The app plays a MIDI port itself: pick it at the top, <b>MAP</b> sets the CCs and the chord. <b>STAGE</b> (or <kbd>F</kbd>): only the show, full screen.'},
     {'icon': 'list', 'title': 'Several synths', 'text': 'One H4ND LINK per synth. Each gets your hands and plays them its own way: cutoff on the pad, chords on the keys, volume on the drone.'},
     {'icon': 'hand', 'title': 'CALIBRATE', 'text': 'In the app: hold your hand far, click FAR; near, click NEAR. Now distance fits your room. I fit in a 6 mm hole.'},
     {'icon': 'save', 'title': 'SAVE', 'text': 'In the bar: your own preset in <b>Documents / SWTD AUDIO / H4ND LINK Presets</b>. Channel and output stay with the project.'}, ZOOM, SIZE],
    [{'icon': 'eye', 'title': 'Light on the hand', 'text': 'A lamp in front of you, not a window behind you. The camera needs to see your fingers. So do I. Envious, mostly.'},
     {'icon': 'hand', 'title': 'Arm\'s length', 'text': 'Hand and forearm in the picture, palm to the camera. Too close and your fingers leave the frame.'},
     {'icon': 'fire', 'warn': True, 'title': 'A fist is a command', 'text': 'Scratching your nose with a fist freezes the chord. LATCH: the next fist lets go. Or PANIC.'}],
    [{'summary': 'How it talks', 'rows': [['The app', 'Camera and tracking (Google MediaPipe) in your browser; nothing is uploaded'], ['The link', 'A socket on this computer only: 127.0.0.1, ports 47861 to 47868, one per H4ND LINK'], ['Who may connect', 'H4ND\'s own page and pages on your computer; other websites are turned away'], ['Rate', 'Up to 60 hands a second; CCs at most every 4 ms, only when they change']]},
     {'summary': 'The chord, by fingers', 'rows': [['1', 'The root'], ['2', 'Root and fifth (on the scale)'], ['3', 'A triad'], ['4', 'A seventh chord'], ['5', 'A ninth chord (pentatonic: a stacked chord with no wrong note)']]}],
    concept={'nav': 'How it works', 'title': 'Camera, browser, DAW', 'text': 'The app sees your hand and sends it to every open H4ND LINK. Each one turns it into MIDI with its own settings.',
             'cards': [{'l': 'HAND', 'small': 'in the air', 'c': C['pink']}, {'l': 'APP', 'small': 'camera, browser', 'c': C['cyan']}, {'l': 'H4ND LINK', 'small': 'in the DAW', 'c': C['teal']}, {'l': 'MIDI', 'small': 'to any synth', 'c': C['orange']}],
             'say': 'Your hand goes in, MIDI comes out. I go nowhere. I\'m screwed to a panel.'},
    env=None, sec_text='Seven sections: the sensor, height, distance, the chord, freeze, hands, output.', cc74=False,
    disclaimer='H4ND and H4ND LINK by swtdr34mz (SWTD AUDIO). Hand tracking by Google MediaPipe (Apache 2.0).')

# =============================================================================================== MATRATZE ===
M['matratze'] = manual('matratze', 'MATRATZE',
    'A semi-modular para / poly synth in the spirit of the Moog Matriarch: four oscillators per voice, two stereo ladder filters, a dark stereo delay, 74 patch points, splitters, POLY 4 / 8, WIDE VOICES and a LOW SPLIT bass.',
    'Hi. I\'m <b>P0TI</b>. A semi-modular. It plays without a single cable. Then you add one. Then forty. Then it\'s 4 a.m.',
    [{'no': 'STEP 1', 'title': 'Load it', 'text': 'Put MATRATZE on an instrument track. It\'s under the maker <b>swtdr34mz</b>.'},
     {'no': 'STEP 2', 'title': 'Pick a sound', 'text': 'The bar at the top: <kbd>◀</kbd> <kbd>▶</kbd> or click the name for the list. 10 factory sounds, starting with DEEP MATRON.', 'img': 'bar'},
     {'no': 'STEP 3', 'title': 'Pull a cable', 'text': 'Drag from an <b>OUT</b> jack to an <b>IN</b> jack. Try LFO <b>WAVE OUT</b> into <b>CUTOFF 1 IN</b>. Right-click a cable to remove it.'}],
    [S('ARP / SEQ', 'Arpeggiator and sequencer', 'orange', 'sec0', 'Arpeggio or 4 sequences x 3 banks.', [
        ['MODE', 'ARP, SEQ, or REC to record a sequence.'], ['RATE / DIV', 'Speed, or the division of an external clock (RATE / DIV IN).'],
        ['DIRECTION, OCT / BANK', 'Order, forward-backward or random; 1-3 octaves or the bank.'], ['SEQUENCE', 'Which of the four.'],
        ['REST, TIE, RATCHET', 'While recording: a pause, a held note, a repeated step.'], ['CV, VEL, GATE OUT', 'The sequence as signals to patch.']]),
     S('MODULATION', 'Modulation', 'purple', 'sec1', 'The LFO, through the MOD wheel.', [
        ['RATE, WAVEFORM', '0.07 Hz to 1.3 kHz; sine, saw, ramp, square, staircase, smooth random, S/H, noise.'],
        ['PITCH AMT, PITCH MOD ASSIGN', 'How much pitch, and on which oscillators: 1&amp;3, ALL, 2&amp;4.'],
        ['CUTOFF AMT, PULSE WIDTH AMT', 'Filter wobble; pulse width.'], ['SYNC IN, RATE IN', 'Restart it; move its speed.'],
        ['WAVE, S/H, NOISE OUT', 'Patch them anywhere.']]),
     S('UTILITIES', 'Attenuators and mults', 'grey', 'sec2', 'Small helpers for cables.', [
        ['The four jacks on top', 'Two passive mults: one signal to several places.'],
        ['ATTENUATOR, INPUT, OUTPUT', 'Scale a signal; the first one cascades into the second.'], ['CV IN', 'Turns it into a VCA: ring modulation.']]),
     S('OSCILLATORS', 'Four oscillators', 'yellow', 'sec3', 'Four in every voice.', [
        ['OCTAVE', '16\' to 2\'.'], ['WAVEFORM', 'Triangle, saw, square, narrow pulse.'], ['FREQUENCY', 'Oscillators 2-4: ±7 semitones.'],
        ['SYNC ENABLE, the LEDs', 'Hard sync 1 &gt; 2 &gt; 3 &gt; 4; the LEDs pick who follows.'],
        ['PITCH IN, PWM IN, LIN FM IN', 'Pitch (it cascades into the next ones), pulse width, linear FM.'], ['WAVE OUT', 'One oscillator alone.']]),
     S('MIXER', 'Mixer', 'teal', 'sec4', 'Four channels and noise.', [
        ['OSCILLATOR 1-4, NOISE', 'Levels. Past noon it saturates; loud channels push the others down a little.'], ['OSC / NOISE IN, OUTPUT', 'Anything in; the mix out.']]),
     S('FILTERS', 'Two ladder filters', 'red', 'sec5', 'Two 24 dB ladders. Creamy, not biting.', [
        ['CUTOFF', 'Both filters.'], ['SPACING', 'Pulls filter 1 away from filter 2.'], ['RESONANCE 1 / 2', 'Whistles past 3 o\'clock.'],
        ['FILTER MODE', 'SERIES (HP into LP), STEREO (LP left, LP right), PARALLEL (HP plus LP).'],
        ['ENVELOPE AMT, KB TRACKING', 'Envelope 1 up or down; high notes brighter.'], ['VCF / CUTOFF IN, VCF OUT', 'Patch into and out of each filter.']]),
     S('UTILITIES 2', 'Attenuator and LFO 2', 'grey', 'sec6', 'One more attenuator and a second LFO.', [
        ['ATTENUATOR, INPUT, OUTPUT, CV IN', 'Scale a signal; CV IN makes it a VCA.'], ['LFO RATE', 'LFO 2.'], ['TRI OUT, SQUARE OUT', 'Its two shapes.']]),
     S('ENVELOPES', 'Envelope generators', 'blue', 'sec7', 'Left: the filter. Right: the amp. 2 ms to 10 s.', [
        ['ATTACK, DECAY, SUSTAIN, RELEASE', 'The usual four.'], ['TRIGGER IN', 'Start it from any signal.'],
        ['ENV END OUT', 'A pulse at the end. Patch it into TRIGGER IN: it loops.'], ['ENV OUT', 'The envelope itself, to patch.']]),
     S('STEREO DELAY', 'Stereo delay', 'cyan', 'sec8', 'Two dark bucket brigades, 35-780 ms.', [
        ['TIME, SPACING', 'Delay time; left and right apart.'], ['FEEDBACK', 'Repeats. Runs away past 2 o\'clock.'], ['MIX', 'Dry to wet.'],
        ['SYNC / TAP, PING PONG', 'To the tempo or tapped; bouncing left-right.'], ['The jacks', 'Into each line, their times, the mix.']]),
     S('OUTPUT', 'Output', 'grey', 'sec9', 'The VCAs.', [
        ['MAIN VOLUME', 'Loudness.'], ['VCA MODE', 'AMP ENV, SPLIT (filter envelope left, amp envelope right) or DRONE.'],
        ['VOICE MODE', 'PARAPHONY: notes share or stack.'], ['MULTI TRIG', 'Every key restarts the envelopes.'], ['VCA / CV IN', 'Patch into the amps.']]),
     S('PLAY', 'Playing', 'pink', 'sec10', 'Voices, split, glide, wheels.', [
        ['GLIDE', 'Slide between notes.'], ['PLAY, HOLD, TAP', 'Start the arp / sequence; latch it; tap the tempo.'],
        ['MODE', 'PARA 1, 2, 4, or POLY 4 / POLY 8: every voice its own filters and envelopes.'],
        ['WIDE VOICES, SPREAD', 'Voices across the stereo field, each a little different.'],
        ['LOW SPLIT', 'A bass voice below SPLIT KEY: OCTAVE, LEVEL.'], ['PITCH, MOD', 'The wheels.']])],
    [{'icon': 'list', 'title': 'Splitters', 'text': '<b>+ SPLITTER</b> drops a seven-jack rosette on the panel. One signal to six places, or many mixed into one. As many as you like.'},
     {'icon': 'eye', 'title': 'STUDIO VIEW', 'text': 'Every control as a fader, nothing behind a menu. DARK / BRIGHT and SYNC BEND for the delay live here.'},
     {'icon': 'hand', 'title': 'CABLES', 'text': 'The switch at the top hides the cables. They still work. Like my feelings.'},
     ZOOM, SIZE],
    [{'icon': 'ear', 'warn': True, 'title': 'FEEDBACK past 2 o\'clock', 'text': 'The delay runs away. Beautiful. Loud. Pull it back.'}, LOUD, LOST, SAVEIT],
    [{'summary': 'Filter modes', 'rows': [['SERIES', 'Highpass into lowpass'], ['STEREO', 'Lowpass left, lowpass right'], ['PARALLEL', 'Highpass plus lowpass']]},
     {'summary': 'Voice modes', 'rows': [['PARA 1, 2, 4', 'One filter pair for all notes'], ['POLY 4 / 8', 'Every voice its own filters, envelopes and four oscillators']]}],
    sec_text='Patching on top, envelopes and delay below, playing on the right.',
    save={'signs': [{'icon': 'save', 'title': 'SAVE', 'text': 'Your sound in <b>Documents / MATRATZE / Presets</b>.'}, {'icon': 'list', 'title': 'FOLDER', 'text': 'Opens that folder, or imports presets (.mzp, or a .zip of them).'}]},
    disclaimer='MATRATZE by swtdr34mz. Unofficial and independent; not made, endorsed or supported by Moog Music.')

# ================================================================================================== KIRRE ===
M['kirre'] = manual('kirre', 'KIRRE',
    'A virtual analog synth in the spirit of the Waldorf Kyra: two oscillator groups with 128 waves, subs, the HYPERSAW, DUAL MODE, two ladder filters, three envelopes with SLOPE, three LFOs, a mod matrix, the arpeggiator and seven effects. Up to 32 voices, MPE.',
    'Hi. I\'m <b>P0TI</b>. Petrol metallic, copper print, walnut cheeks. This synth dresses better than I do. Low bar. I\'m a knob.',
    [{'no': 'STEP 1', 'title': 'Load it', 'text': 'Put KIRRE on an instrument track. It\'s under the maker <b>swtdr34mz</b>.'},
     {'no': 'STEP 2', 'title': 'Pick a patch', 'text': '<b>dec</b> / <b>inc</b>, or click the display for the list. 38 factory patches.', 'img': 'sec1'},
     {'no': 'STEP 3', 'title': 'Select, then turn', 'text': 'Like the original: the small keys pick what the knobs next to them set. Press <b>filter 2</b>, then turn <b>cutoff</b>. The bright LED is the one you edit.'}],
    [S('VOICE', 'Voice', 'grey', 'sec0', 'How many and how they play.', [
        ['dual, detune, width', 'Two voices per key, detuned, spread in stereo.'], ['mono', 'One voice, legato glide.'],
        ['mpe', 'Every note its own bend, pressure and slide.'], ['glide, bend', 'Slide; bend range.'], ['voices', '8, 16, 24 or 32.']]),
     S('PATCH', 'Patch', 'blue', 'sec1', 'The display shows the last thing you moved.', [
        ['The display', 'Click: the patch list (also Open patch folder, Import patches...). Wheel: next patch.'],
        ['value', 'Steps the last parameter; otherwise the patch.'], ['dec, inc', 'Patch back / forward.'],
        ['write, compare', 'Save (Documents / KIRRE / Patches); saved against edited.'], ['faders', 'Every parameter at once, no select keys.']]),
     S('MASTER', 'Master', 'grey', 'sec2', 'The end of the chain.', [['volume, tune', 'Loudness; tuning.']]),
     S('OSC 1', 'Oscillator group 1', 'orange', 'sec3', 'Saw, pulse and one wave, all at once.', [
        ['tune', '±24 semitones.'], ['wavetable', '128 waves in eight families; the small screen shows it.'], ['width', 'Pulse width.'],
        ['MIX: saw, wave, pulse', 'Each one\'s level.'], ['vibrato, pwm', 'LFO 1 on the pitch; LFO 2 on the pulse width.']]),
     S('OSC 2', 'Oscillator group 2', 'orange', 'sec4', 'The same, plus detune.', [['detune', '±50 cents.'], ['The rest', 'As OSC 1.']]),
     S('SUBS', 'Subs', 'yellow', 'sec5', 'One under each group.', [['sub 1, sub 2', 'Which one you set.'], ['saw, square, pulse, triangle', 'Its shape.'], ['level, detune, -1 oct', 'Loudness; pitch; an octave down.']]),
     S('HYPERSAW', 'Hypersaw', 'red', 'sec6', 'OSC 1\'s saw becomes six.', [['on', 'Switch it in.'], ['intensity, spread', 'How many; how far apart.'], ['sub', 'The outer two an octave down.']]),
     S('COMMON', 'Common', 'purple', 'sec7', 'Between the oscillators and the filters.', [['sync', 'Hard sync.'], ['fm', 'OSC 2\'s wave on OSC 1.'], ['drive', 'Into the filters.'], ['AUX: noise / ring mod, level, noise hp', 'A third source.']]),
     S('FILTERS', 'Filters', 'red', 'sec8', 'Two ladders, LP / BP / HP, 12 or 24 dB.', [
        ['filter 1, filter 2', 'Which one you set.'], ['cutoff, resonance', 'Brightness; whistle.'], ['env, key, velocity', 'Envelope 2; keys; touch.'],
        ['lfo 2, lfo 3', 'Wobble.'], ['ROUTING', 'single, serial, parallel, dual stereo (1 left, 2 right).'], ['balance', 'Between the two.']]),
     S('ENVELOPES', 'Envelopes', 'green', 'sec9', 'amp, filter, aux.', [['attack decay sustain release', 'The usual four.'], ['slope', 'The sustain keeps moving while you hold the key.']]),
     S('LFO', 'LFOs', 'teal', 'sec10', 'Three of them, 16 shapes.', [['lfo 1-3', 'Which one.'], ['shape, rate, clock', '0.1-12.8 Hz or in tempo.'], ['delay', 'Starts late (1, 2).'], ['mono, poly, random', 'One for all, one per voice, random start.']]),
     S('AMP', 'Amp', 'grey', 'sec11', 'Loudness.', [['level, velocity, pan', 'Loudness; harder = louder; place.'], ['tremolo, auto pan', 'Wobble the volume; the place.']]),
     S('MOD MATRIX', 'Mod matrix', 'pink', 'sec12', 'Six slots.', [['1-6', 'Which slot.'], ['source, target, amount', 'Wheel, velocity, pressure, slide, LFOs, envelopes, random; 27 targets; how much.']]),
     S('ARPEGGIATOR', 'Arpeggiator', 'blue', 'sec13', 'Up, down, chord, random.', [['on, hold, sync', 'Start; latch; the DAW\'s tempo.'], ['mode, range, pattern', 'Direction; 1-3 octaves; 16 patterns.'], ['division, gate, tempo', 'Note value; length; its own tempo.']]),
     S('EFFECTS', 'Effects', 'cyan', 'sec14', 'Seven in a row, a limiter at the end. Above every knob: what it does right now.', [
        ['eq lo, eq hi', 'Shelves and two mids.'], ['formant, dist', 'Vowels; rectifiers, crushers, gnasher.'], ['phaser, chorus', 'Chorus, flanger, doubler, slapback.'], ['delay, reverb', 'Stereo or ping-pong; space.']])],
    [{'icon': 'voices', 'title': 'MPE', 'text': 'Press <b>mpe</b>: every note gets its own bend, pressure and slide. Bend range 12/24/48 on the fader page.'},
     {'icon': 'list', 'title': 'faders', 'text': 'Every parameter at once, same window size. <b>panel</b> goes back.'}, ZOOM, SIZE],
    [LOUD, LOST, SAVEIT],
    [{'summary': 'Filter routing', 'rows': [['single', 'Filter 1 only'], ['serial', '1 into 2'], ['parallel', 'Both, mixed with balance'], ['dual stereo', 'Filter 1 left, filter 2 right']]},
     {'summary': 'Wave families', 'rows': [['Basic, Analog, FM, Overtone', '16 waves each'], ['Vocal, Digital, Organ, Metal', '16 waves each']]}],
    sec_text='Voice and patch on top, oscillators below, then filters and modulation, effects at the bottom.',
    disclaimer='KIRRE by swtdr34mz. Unofficial and independent; not made, endorsed or supported by Waldorf.')

# =========================================================================================== SUPER GEMEIN ===
M['super-gemein'] = manual('super-gemein', 'SUPER GEMEIN',
    'A twenty-voice, two-layer binaural hybrid synth in the spirit of the UDO Super Gemini: super-wave DDS oscillators, cross mod, a 4-pole low-pass with drive, an arpeggiator and 64-step sequencer per layer, chorus, delay, and CHIMERA, the monster mode.',
    'Hi. I\'m <b>P0TI</b>. Two synths in one. UPPER in white, LOWER in cyan. Twins. They argue. You get the sound.',
    [{'no': 'STEP 1', 'title': 'Load it', 'text': 'Put SUPER GEMEIN on an instrument track. It\'s under the maker <b>swtdr34mz</b>.'},
     {'no': 'STEP 2', 'title': 'Pick a sound', 'text': '<b>PREV</b> / <b>NEXT</b>, or click the display for the list.', 'img': 'top'},
     {'no': 'STEP 3', 'title': 'Pick a layer, then turn', 'text': 'EDIT <b>UPPER</b>, <b>LOWER</b> or <b>BOTH</b>: the knobs edit that layer, their colour shows which. Then grab <b>LPF</b> in VCF.'}],
    [S('LFO 1', 'LFO 1', 'teal', 'sec6', 'One per voice, up to audio rate.', [['RATE, DELAY', 'Speed; starts late.'], ['LR PHASE', 'Left and right apart (SPREAD).'], ['Shape, RESET', 'Shape; free, once, or restart per note.'], ['DDS 2, DDS 1, NORM', 'Where it goes.']]),
     S('DDS MODULATOR', 'DDS modulator', 'purple', 'sec7', 'Moves the oscillators.', [['LFO 1, ENV 1', 'Pitch modulation of DDS 1, DDS 2 or both.'], ['DETUNE, PW, PWM', 'Super-wave spread (DRIFT); pulse width; its movement.'], ['CROSS MOD', 'DDS 2 on DDS 1 (RING MOD in shift).']]),
     S('OSCILLATORS', 'Oscillators', 'orange', 'sec8', 'DDS 1: a centroid and six sisters across the stereo field. DDS 2: RING, SYNC, the SUB.', [['Wave switches', 'The shape of each.'], ['16 8 4 2', 'Octave.'], ['TUNE', 'DDS 2 against DDS 1.'], ['SYNC, RING, NORM', 'DDS 2\'s mode.']]),
     S('MIXER', 'Mixer', 'yellow', 'sec9', 'DDS 1 against DDS 2.', [['MIX', 'The balance (PAN in shift).']]),
     S('VCF', 'Filter', 'red', 'sec10', 'A high-pass, then an analogue-modelled 4-pole low-pass.', [['DRIVE', 'Into the filter.'], ['HPF, LPF, RES', 'Low end; brightness; whistle.'], ['ENV, LFO 1, DDS 2', 'What moves the cutoff, and how much.'], ['KEYTRACK', 'High notes brighter.']]),
     S('EDIT', 'Edit', 'grey', 'sec11', 'Which layer the knobs edit.', [['UPPER, LOWER, BOTH', 'Their colour shows which.']]),
     S('VCA', 'Amp', 'grey', 'sec12', 'Loudness.', [['ENV LEVEL', 'Loudness.'], ['DYNAMICS', 'Velocity: off, half, full.'], ['Gate / ENV 2', 'Organ or envelope.'], ['LFO 1, DDS 2', 'Tremolo; audio-rate AM.']]),
     S('ENVELOPES', 'Envelopes', 'green', 'sec13', 'Two, ADSR.', [['A D S R', 'The usual four.'], ['KEYTRACK', 'High notes faster.'], ['LOOP, INV, NORM', 'Envelope 1 loops or turns upside down.']]),
     S('DLY', 'Delay send', 'cyan', 'sec14', 'How much goes into the delay.', [['SEND', 'Per layer.']]),
     S('DELAY', 'Delay', 'cyan', 'sec15', 'Per layer.', [['TIME, FEEDBACK', '1 ms to seconds; repeats.']]),
     S('LIGHT', 'Light', 'yellow', 'sec16', 'The lamp over the panel.', [['SCENE', 'STUDIO, DAYLIGHT, EVENING, STAGE, NIGHT.'], ['The lamp', 'Drag it anywhere: shadows and gloss follow.'], ['WARM / COOL, SOFT / HARD', 'Colour; light.']]),
     S('HOLD', 'Hold', 'grey', 'sec17', 'Latch the notes.', [['LOWER, UPPER', 'Per layer.']]),
     S('KEYBOARD', 'Keyboard', 'grey', 'sec18', 'How the layers share the keys.', [['SINGLE', 'One layer.'], ['DUAL', 'Both stacked.'], ['SPLIT', 'LOWER left, UPPER right (NOTE sets the point).']]),
     S('VOICE ASSIGN', 'Voice assign', 'blue', 'sec19', 'Twenty voices.', [['MODE', 'SOLO, LEGATO, POLY 1, POLY 2.'], ['UNISON', 'Stack them (UL SIZE in shift).'], ['BINAURAL', 'Every super voice a full left and a full right synth.']]),
     S('ARP / SEQ', 'Arpeggiator and sequencer', 'orange', 'sec20', '64 steps per layer.', [['ON, CLK DIV, SYNC', 'Start; note value; the DAW\'s tempo (EXT CLK).'], ['RANGE, MODE', '1-4 octaves; up, down, U&amp;D, random, SEQ.'], ['SEQ REC, TRACK', 'Record; step, slide, accent, rest, length.']]),
     S('MOD ASSIGN', 'Mod assign', 'pink', 'sec21', 'Sources 1-8 onto destinations A-H.', [['MOD AMOUNT', 'How much (FINE ADJ in shift).'], ['1-8, A-H', 'Pick the source, pick the destination.'], ['CLEAR', 'Removes it.'], ['PERF, PATCH', 'A / B banks.']]),
     S('LFO 2 / DEST', 'LFO 2', 'teal', 'sec22', 'One for all voices.', [['RATE, DELAY', 'Speed; starts late.'], ['Destinations', 'DDS 1, DDS 2, both; UPPER, LOWER, both.'], ['LFO 2, BENDER faders', 'How much on DDS, VCF, VCA; the bender\'s range.']]),
     S('PERFORMANCE', 'Performance', 'grey', 'sec23', 'Playing.', [['TRANSPOSED, OCT- OCT+', 'Transpose.'], ['PORTAMENTO', 'Glide, per layer.'], ['The ribbon, the bender', 'Bend.']]),
     S('CHIMERA', 'Chimera', 'purple', 'sec24', 'The monster mode. One button wakes it; off, the synth plays as it always did.', [
        ['TWINS: U&gt;L FM, RING, MORPH', 'Upper sweeps lower\'s filter; the layers ring-modulated; upper glides towards lower.'],
        ['SCAN, SCAN LFO', 'DDS 1 through 32 alternative waves, also on its own.'], ['FILTER: MODE, FOLD', 'LP2, BP, HP; a wavefolder.'],
        ['DIRT, CRUSH', 'Grit.'], ['SPACE: REVERB, SIZE, MIX, PING-PONG', 'Plate or hall, shimmer.'], ['PLAY: RIB HOLD, MPE', 'The ribbon keeps its bend; MPE on the lower zone.']])],
    [{'icon': 'voices', 'title': 'BINAURAL', 'text': 'Every super voice becomes a full left and a full right synth. On headphones: the room gets very wide.'},
     {'icon': 'split', 'title': 'Two layers', 'text': 'SINGLE, DUAL or SPLIT. Each layer its own arpeggiator, sequencer, chorus and delay.'}, ZOOM, SIZE],
    [{'icon': 'ear', 'warn': True, 'title': 'CHIMERA + DIRT', 'text': 'The twins wake up angry. Speakers down first.'}, LOST, SAVEIT],
    [{'summary': 'Keyboard modes', 'rows': [['SINGLE', 'One layer'], ['DUAL', 'UPPER and LOWER stacked'], ['SPLIT', 'LOWER left of the split, UPPER right']]}],
    sec_text='The sound from LFO 1 to the VCF on top, then amp and envelopes, then playing, CHIMERA at the bottom right.',
    disclaimer='SUPER GEMEIN by swtdr34mz. Unofficial and independent; not made, endorsed or supported by UDO Audio.')

# ================================================================================================ YR-1998 ===
M['yr-1998'] = manual('yr-1998', 'YR-1998',
    'A virtual analog synth in the spirit of the Roland JP-8080: the SUPER SAW, the FEEDBACK OSC, TRI MOD, thirteen multi-effects, a delay and the arpeggio with its beat patterns. A rack front with a knob, fader or key for every function.',
    'Hi. I\'m <b>P0TI</b>. The super saw. 1998 called. It wants its trance back. We said no.',
    [{'no': 'STEP 1', 'title': 'Load it', 'text': 'Put YR-1998 on an instrument track. It\'s under the maker <b>swtdr34mz</b>.'},
     {'no': 'STEP 2', 'title': 'Pick a patch', 'text': '<b>dec</b> / <b>inc</b>, or click the display for the list. 46 factory patches.', 'img': 'patch'},
     {'no': 'STEP 3', 'title': 'Play the super saw', 'text': 'OSC 1 on <b>super saw</b>, then turn <b>control 1</b> (detune). Then the <b>cutoff</b> fader. Then the neighbours call.'}],
    [S('EFFECTS', 'Effects', 'cyan', 'effects', 'Tone, multi-FX, delay.', [
        ['TONE CONTROL: bass, treble', 'EQ.'], ['MULTI-FX: type, level', 'Super chorus, flanger, phasing, twisting, freeze phase, distortion.'],
        ['DELAY: type, time, feedback, level', 'Panning, short, long, mono.'], ['tempo', 'Delay in the DAW\'s tempo.']]),
     S('LFO 1', 'LFO 1', 'teal', 'lfo1', 'The main wobble.', [['wave', 'Tri, saw, square, S&amp;H.'], ['rate, fade', 'Speed; fades in.'], ['tempo', 'In the DAW\'s tempo.']]),
     S('OSC 1', 'Oscillator 1', 'orange', 'osc1', 'Seven waves; control 1 and 2 do something different on each. The display tells you what.', [
        ['super saw', 'control 1: detune, control 2: the six neighbours.'], ['triangle mod', 'Spread; modulation.'], ['noise', 'Colour; resonance on the note.'],
        ['feedback osc', 'Feedback; length.'], ['square, saw, triangle', 'Pulse width, sync, wavefolder (moved by LFO 1).'], ['ring', 'Ring modulation with OSC 2.']]),
     S('OSC 2', 'Oscillator 2', 'orange', 'osc2', 'Square, saw, triangle, noise.', [['range, fine', '±24 semitones; cents.'], ['control 1, control 2', 'Per wave.'], ['sync', 'Synced to OSC 1.']]),
     S('FILTER', 'Filter', 'red', 'filter', 'HPF, BPF, LPF, -12 or -24 dB.', [['cutoff, resonance', 'The faders.'], ['key follow', 'High notes brighter.'], ['lfo 1 depth', 'Wobble.']]),
     S('AMP', 'Amp', 'grey', 'amp', 'Loudness.', [['level, velocity', 'Loudness; harder = louder.'], ['lfo 1 depth', 'Tremolo.']]),
     S('MODULATION', 'LFO 2 and portamento', 'purple', 'mod', 'LFO 2 and glide.', [['pitch, filter, amp', 'Where LFO 2 goes; used ones glow.'], ['rate, depth', 'Speed; how much.'], ['PORTAMENTO: on, time', 'Slide between notes.']]),
     S('OSC COMMON', 'Osc common', 'yellow', 'common', 'Between the oscillators.', [['osc shift', '±2 octaves.'], ['balance', 'OSC 1 against OSC 2.'], ['x-mod depth', 'OSC 2 on OSC 1\'s pitch.'], ['wheel vibrato, a.touch cutoff, lfo 1 depth', 'Mod wheel; pressure; LFO on pitch.']]),
     S('ENVELOPES', 'Envelopes', 'green', 'env', 'Three, on faders.', [['PITCH: depth, A, D', 'A pitch blip at the start.'], ['FILTER: depth, A D S R, velo', 'Moves the cutoff.'], ['AMP: A D S R', 'Loudness.']]),
     S('CONTROL', 'Control and volume', 'grey', 'control', 'How it plays.', [['mono, legato, unison', 'One voice; slide; all stacked.'], ['detune, bend', 'Unison spread; bend range.'], ['level', 'Volume.']]),
     S('PATCH', 'Patch', 'blue', 'patch', 'The display shows the last thing you moved.', [['The display', 'Click: the list. Wheel: next patch.'], ['value', 'Steps the last parameter; otherwise the patch.'], ['dec, inc, write, compare', 'Back; forward; save (Documents / YR-1998 / Patches); saved against edited.'], ['faders', 'Every parameter at once.']]),
     S('ARPEGGIATOR', 'Arpeggiator', 'pink', 'arp', 'With beat patterns.', [['on, hold, host sync', 'Start; latch; the DAW\'s tempo.'], ['tempo, mode, range', 'Its own tempo; up, down, up&amp;down, random, as played; 1-4 octaves.'], ['beat', '16 patterns: 1/4 to 1/32, swing, trance gate, gallop, echo...']])],
    [{'icon': 'list', 'title': 'faders', 'text': 'Every parameter at once. <b>panel</b> goes back.'},
     {'icon': 'phone', 'title': 'PHONE', 'text': 'Switch it on, scan the QR code (same Wi-Fi): your phone becomes a remote.'}, SIZE],
    [{'icon': 'ear', 'warn': True, 'title': 'Unison + super saw', 'text': 'Very wide, very loud. Your neighbours have been warned since 1998.'}, LOST, SAVEIT],
    [{'summary': 'OSC 1 waves', 'rows': [['super saw', 'Detune; mix of the six neighbours'], ['triangle mod', 'Spread; modulation'], ['noise', 'Colour; resonance'], ['feedback osc', 'Feedback; length'], ['square', 'Pulse width; PWM from LFO 1'], ['saw', 'Sync; sync from LFO 1'], ['triangle', 'Wavefolder; fold from LFO 1']]}],
    sec_text='Effects on top, the voice in the middle rows, playing at the bottom.',
    disclaimer='YR-1998 by swtdr34mz. Unofficial and independent; not made, endorsed or supported by Roland.')

# ================================================================================================ HD-0815 ===
M['hd-0815'] = manual('hd-0815', 'HD-0815',
    'A 4-voice drum and drone synth in the spirit of the Erica Synths Pērkons HD-01: four lanes with nine engines, a 4 x 16 step sequencer with odds, ratchets and locks, a bucket echo, WOBBLE, SQUASH, and drag-out WAV and MIDI.',
    'Hi. I\'m <b>P0TI</b>. Four lanes: THUNDER, RUMBLE, CRACK, HISS. Sounds like my weekend.',
    [{'no': 'STEP 1', 'title': 'Load it', 'text': 'Put HD-0815 on an instrument track. It\'s under the maker <b>swtdr34mz</b>.'},
     {'no': 'STEP 2', 'title': 'Pick a kit', 'text': 'The arrows at the top, or click the name for the list. 5 factory kits.', 'img': 'bar'},
     {'no': 'STEP 3', 'title': 'Press PLAY', 'text': '<b>PLAY</b> at the bottom left. Click the steps of a lane to add or remove hits.'}],
    [S('LANES 1-4', 'The four lanes', 'orange', 'sec5', 'THUNDER, RUMBLE, CRACK, HISS. Each its own voice and its own 16 steps.', [
        ['ENGINE, FLAVOR', 'The engine (1-3) and its flavour (A-C): folder, waves, boom, FM, snap, slap, string, hiss, metal, tape.'],
        ['The display', 'Which engine, and what SHAPE A and B do.'], ['PITCH, DECAY', 'Tone; length.'], ['SHAPE A, SHAPE B', 'The engine\'s two own controls.'],
        ['TONE, FILTER', 'The filter; LP, BP or HP.'], ['DIRT, ECHO, LEVEL', 'Grit; into the bucket echo; loudness.'], ['1-16, TAP', 'The steps; play the voice by hand.']]),
     S('SEQUENCER', 'Function keys', 'yellow', 'seq', 'Hold a key, then click a step: the display shows what it would choose.', [
        ['SHIFT, PLAY, REC, RESET', 'Second functions; start (HOST: with the DAW); record knob moves; to step 1 (TAP TEMPO).'],
        ['LENGTH, RATE, SWING, GROOVE', 'A lane\'s last step (MASTER: all); speed; shuffle; feel.'], ['DIRECTION, REPEAT', 'Play mode; ratchets.'],
        ['1 IN N, N IN M, CHANCE', 'Every n-th time; n out of m; probability.'], ['CLEAR, WOBBLE', 'Clear a lane (ALL); a step\'s wobble.'], ['PATTERN', '64 patterns; CHAIN CLR.']]),
     S('CLOCK', 'Clock', 'grey', 'sec0', 'Tempo.', [['TEMPO', 'Speed; the display shows it.']]),
     S('BUCKET ECHO', 'Bucket echo', 'cyan', 'sec1', 'A dark echo, fed by each lane\'s ECHO.', [['TIME, REPEATS', 'Delay; feedback.'], ['SYNC', 'To the tempo.']]),
     S('WOBBLE', 'Wobble', 'purple', 'sec2', 'An LFO on the steps with WOBBLE.', [['RATE, SHAPE, DEPTH', 'Speed; shape; how much.'], ['SYNC', 'To the tempo.']]),
     S('SQUASH', 'Squash', 'red', 'sec3', 'A compressor on everything. GR shows it working.', [['THRESH, RELEASE', 'Where it starts; how fast it lets go.'], ['AMOUNT, MAKEUP', 'How hard; loudness back.']]),
     S('OUT', 'Out', 'grey', 'sec4', 'The end.', [['VOLUME', 'Loudness.'], ['WAV, MIDI', 'Drag one onto a DAW track: the pattern as audio or as notes.']])],
    [{'icon': 'drum', 'title': 'SETUP', 'text': 'MODE DAWLESS (the sequencer plays) or DAW (your DAW plays the voices with notes 36-39). OUTS MIX or SPLIT: one output per voice.'},
     {'icon': 'eye', 'title': 'LIGHT', 'text': 'Five scenes; drag the lamp anywhere. COLOUR and SHADOW. GFX HQ or SQ for slower computers.'},
     {'icon': 'save', 'title': 'SAVE, KIT', 'text': 'Your own kits next to the 5 factory ones.'}, SIZE],
    [{'icon': 'ear', 'warn': True, 'title': 'REPEATS up', 'text': 'The bucket echo feeds itself. A drone appears. Sometimes that\'s the point.'}, LOST, SAVEIT],
    [{'summary': 'Lanes and MIDI', 'rows': [['THUNDER', 'Note 36'], ['RUMBLE', 'Note 37'], ['CRACK', 'Note 38'], ['HISS', 'Note 39']]}],
    env=None, cc74=True, sec_text='Four lanes on the left, the effects column on the right, function keys at the bottom.',
    disclaimer='HD-0815 by swtdr34mz. Unofficial and independent; not made, endorsed or supported by Erica Synths.')

# =============================================================================================== HOLYMOLY ===
M['holymoly'] = manual('holymoly', 'HOLYMOLY',
    'A 4, 8 or 16-voice analog/digital hybrid in the spirit of the DSI Poly Evolver: two analog and two digital oscillators per voice, a stereo Curtis-style low pass, tuned feedback, a delay, distortion, a 4 x 16 sequencer. Loads Evolver .syx.',
    'Hi. I\'m <b>P0TI</b>. Two analog oscillators, two digital ones, a feedback loop and a sequencer. It\'s complicated. Like my feelings. Let\'s start small.',
    [{'no': 'STEP 1', 'title': 'Load it', 'text': 'Put HOLYMOLY on an instrument track. It\'s under the maker <b>swtdr34mz</b>. No keys on the panel: play it from your keyboard or the DAW.'},
     {'no': 'STEP 2', 'title': 'Pick a sound', 'text': '<kbd>- / NO</kbd> and <kbd>+ / YES</kbd> beside the displays, or click the display: the full list. Three SIGNATURE sounds to learn from, the rest is yours to make.'},
     {'no': 'STEP 3', 'title': 'Turn the filter', 'text': '<b>FREQUENCY</b> in LOW PASS FILTER. Then <b>STUDIO</b> (bottom right): everything on one screen. No menus. I\'d like that for my life.'}],
    [S('ENVELOPE 3', 'Envelope 3', 'purple', 'sec0', 'A spare envelope. Send it anywhere.', [['DESTINATION', 'Where it goes: pitch, FM, delay, anything.'], ['AMOUNT, VELOCITY', 'How much (also negative); harder plays more.'], ['DELAY, ATTACK, DECAY, SUSTAIN, RELEASE', 'Waits first; rises; falls; holds; fades.']]),
     S('LFOs', 'Four LFOs', 'purple', 'sec1', 'Pick one with its key, then the knobs edit it.', [['1-4', 'Which LFO.'], ['FREQUENCY', 'Speed; past the top in time with the clock.'], ['SHAPE', 'Triangle, reverse saw, saw, square, random.'], ['AMOUNT, DESTINATION', 'How much; where to.'], ['KEY SYNC', 'Starts again on every note.']]),
     S('MODULATORS', 'Modulators', 'pink', 'sec2', 'Four free slots and the fixed controllers.', [['1-4', 'Which slot.'], ['SOURCE, DESTINATION, AMOUNT', 'What moves; what it moves; how much (also negative).'], ['FIXED', 'Mod wheel, pressure, breath, velocity, foot, input peak, envelope follower: each its own amount and destination.']]),
     S('MISC PARAMETERS', 'Misc parameters', 'grey', 'sec3', 'The small print.', [['SELECT', 'A line of the list.'], ['VALUE', 'Its setting: trigger, key mode, transpose, bend range, slop, input mode, envelope shape, input hack.']]),
     S('OSCILLATORS', 'Oscillators', 'blue', 'sec4', 'Pick one with its key: 1 and 2 analog (left / right), 3 and 4 digital.', [['FREQUENCY, FINE', 'Pitch in semitones; fine tune.'], ['SHAPE', 'Analog: saw, triangle, saw/tri, pulse widths. Digital: 128 waves.'], ['LEVEL, GLIDE', 'Loudness; slide.'], ['FM, RING MOD', 'Digital oscillators 3 and 4 bend each other; they ring together.'], ['SHAPE SEQ', 'Digital oscillators: a sequence steps through the waves.'], ['SYNC 2>1', 'Hard sync.']]),
     S('NOISE', 'Noise', 'blue', 'sec5', 'Hiss.', [['LEVEL', 'How much.']]),
     S('EXTERNAL IN', 'External in', 'blue', 'sec6', 'Your audio through the synth (the plugin\'s side input).', [['LEVEL', 'How much goes in.']]),
     S('LOW PASS FILTER', 'Low pass filter', 'orange', 'sec7', 'Curtis-style, one for each side.', [['4/2 POLE', 'Steep or gentle. Only 4-pole sings on its own.'], ['FREQUENCY, RESONANCE', 'Brightness; whistle. The bass thins as it rises: that\'s the Curtis.'], ['ENV AMOUNT, VELOCITY, KEY AMOUNT', 'How far the envelope opens it; harder opens more; higher notes brighter.'], ['ATTACK, DECAY, SUSTAIN, RELEASE', 'How the filter opens; how it falls; where it holds; how it closes.'], ['AUDIO MOD', 'Oscillator 1 shakes the cutoff.'], ['L/R SPLIT', 'Left and right apart: stereo.']]),
     S('AMPLIFIER', 'Amplifier', 'green', 'sec8', 'Volume over time.', [['VCA LEVEL', 'Always open (drones).'], ['ENV AMOUNT, VELOCITY', 'How much the envelope opens it; harder = louder.'], ['ATTACK, DECAY, SUSTAIN, RELEASE', 'Rise; fall; hold; fade.'], ['OUTPUT PAN', 'Stereo modes.']]),
     S('HP FILTER', 'High pass', 'orange', 'sec9', 'Takes the bottom away.', [['FREQUENCY', 'Where.'], ['PRE/POST', 'Before or after the distortion.']]),
     S('TUNED FEEDBACK', 'Tuned feedback', 'red', 'sec10', 'A loop tuned to the note. Strings, flutes, screams.', [['FREQUENCY', 'Its pitch.'], ['LEVEL', 'How much. About 60: a plucked string.'], ['GRUNGE', 'Harsher.']]),
     S('DISTORTION', 'Distortion', 'red', 'sec11', 'Dirt.', [['AMOUNT', 'More = louder and squarer.'], ['PRE/POST', 'Before or after the high pass.']]),
     S('SEQUENCER', 'Sequencer', 'yellow', 'sec12', 'Four rows of 16 steps, each anywhere.', [['1-4', 'Which row the 16 knobs show.'], ['1-16', 'The steps. Row 1 can RESET or REST.'], ['DESTINATION', 'Where the row goes.'], ['CLOCK DIVIDE, BPM, TAP TEMPO', 'Note value; speed; click it in.'], ['START/STOP, RESET', 'Run it; back to step 1.']]),
     S('DELAY', 'Delay', 'teal', 'sec13', 'Three taps, one line.', [['1-3', 'Which tap.'], ['TIME, AMOUNT', 'When; how loud. Short times are tuned: combs and resonance.'], ['FEEDBACK 1, FEEDBACK 2', 'Back into the delay; back into the filter.']]),
     S('OUTPUT HACK', 'Output hack', 'red', 'sec14', 'Fewer bits.', [['AMOUNT', '0 clean, 14 two bits. Crunch.']]),
     S('VOICE VOL', 'Voice volume', 'grey', 'sec15', 'The program\'s level.', [['LEVEL', 'Loudness of this sound.']]),
     S('MASTER', 'Bottom right', 'grey', 'full', 'The whole instrument.', [['VOICES', '4, 8 or 16 voices.'], ['HOST SYNC', 'The clock follows the DAW.'], ['MASTER VOLUME', 'Loudness of everything.'], ['TRANSPOSE', 'Octaves up or down.'], ['STUDIO', 'Everything on one screen.'], ['PHONE', 'Your phone as a remote.']]),
     S('HOLYMOLY MODE', 'Bottom right, red key', 'red', 'full', 'HOLYMOLY\'s own layer over the Evolver. Off: the Evolver exactly as it was. On: it stops being polite.', [['HOLYMOLY', 'On or off. Red when on.'], ['EDIT', 'Opens its page (also HOLYMOLY in STUDIO).'], ['UNISON', 'Up to 8 copies of each oscillator per key.'], ['DETUNE', 'Spreads the copies apart in pitch.'], ['DRIFT', 'Each copy wanders a little on its own.'], ['SPREAD', 'Copies fanned out left and right.'], ['SHAPER', 'A wavefolder before the filter.'], ['DISTORTION 2', 'TUBE, FOLD or HARD, after the filter, with DRIVE and MIX.'], ['MOD SLOTS 5 - 12', 'Eight more mod routings: source, amount, destination.']])],
    [{'icon': 'syx', 'title': 'Evolver .syx', 'text': 'GLOBAL > Load: your Poly Evolver or Evolver programs come in as your own; wave dumps replace the 96 waves. Save: this sound as an edit buffer. None are included.'},
     {'icon': 'zoom', 'title': 'STUDIO', 'text': 'Bottom right. Every page on one screen: the filter as a curve, the envelopes to drag, the 4 x 16 steps to draw. PANEL goes back.'},
     {'icon': 'zoom', 'title': 'Section zoom', 'text': 'Switch it on in the <b>?</b>, then click a section\'s name. <kbd>Esc</kbd> goes back.'}, SIZE, PHONE],
    [{'icon': 'ear', 'warn': True, 'title': 'FEEDBACK + RESONANCE', 'text': 'Tuned feedback and a 4-pole filter scream together. Turn down first.'},
     {'icon': 'voices', 'warn': True, 'title': '16 voices', 'text': 'Twice the CPU of 8. Pick in VOICES.'}, LOST, SAVEIT],
    [{'summary': 'The signal, left to right', 'rows': [['Oscillators 1-4, noise, input', 'Mixed, through the A/D: too hot and CLIP lights'], ['Low pass, amplifier', 'One per side: stereo'], ['High pass, distortion', 'In either order'], ['Tuned feedback, delay', 'The loop and the echoes'], ['Output hack', 'Then out']]},
     {'summary': 'In the GLOBAL menu', 'rows': [['STUDIO', 'The mouse\'s view'], ['HOST SYNC, MPE', 'The DAW\'s clock; each note its own bend and pressure'], ['FINISH', 'A console at the end: warm lows, creamy mids, a quiet exciter (on)'], ['VCM', 'Each voice its own character, as old analog voices have (40 %)'], ['Look A / B', 'Cobalt and amber, or indigo and red']]}],
    env='adsr', sec_text='Laid out like the Poly Evolver keyboard\'s panel, the keys left off.',
    disclaimer='HOLYMOLY by swtdr34mz. Unofficial and independent - not affiliated with Sequential or Dave Smith Instruments; Poly Evolver is their product. No Evolver programs included.')

M['doppelkopf'] = manual('doppelkopf', 'DOPPELKOPF',
    'A quad analog synthesizer in the spirit of the Vermona PERfourMER MKII: four complete mono synths side by side - played alone, stacked, one after another or as a four-voice poly where every voice is a different synth.',
    'Hi. I\'m <b>P0TI</b>. Four synths in one box. Four times the knobs, four times the opinions. Like a card game with four players. Which it is named after. Let\'s deal.',
    [{'no': 'STEP 1', 'title': 'Load it', 'text': 'Put DOPPELKOPF on an instrument track. It\'s under the maker <b>swtdr34mz</b>. No keys on the panel: play it from your keyboard or the DAW.'},
     {'no': 'STEP 2', 'title': 'Pick a sound', 'text': 'Click the window at the top, or <kbd>&#9664;</kbd> <kbd>&#9654;</kbd>. Init and three SIGNATURE sounds to learn from. The rest you make.'},
     {'no': 'STEP 3', 'title': 'Turn CUTOFF', 'text': 'In any strip. Each strip is a whole synth. Then turn <b>PLAYMODE</b> and play the same chord again. Surprised? Good.'}],
    [S('VCO', 'VCO', 'blue', 'sec0', 'One oscillator per strip.', [['WAVE', 'Sine, triangle, square, saw, noise - or EXT: the plugin\'s audio input through this strip\'s filter.'], ['OCTAVE', '32\' to 4\'. HI / LO: the keys ignored, it runs free. A modulator.'], ['GLIDE', 'Slide. AUTO GLIDE (EDIT 5): only when you play legato.'], ['EG INT', 'The envelope bends the pitch. Up or down. Lovely with sync.'], ['TUNE', 'About 7 semitones each way.'], ['LFO INT', 'Left FRQ: vibrato. Right PWM: the square\'s width. Past 70 % the pulse vanishes now and then. On purpose.']]),
     S('VCF', 'VCF', 'orange', 'sec0', 'A 24 dB ladder low pass.', [['CUTOFF', 'Bright or dark.'], ['RESONANCE', 'Past three o\'clock it whistles alone. It gets louder as it rises, a faint hiss with it. Not a bug. A personality.'], ['EG INT', 'The envelope opens it (right) or closes it (left).'], ['LFO INT', 'The LFO moves the cutoff.'], ['TRACK', '0, 50, 100 %: high notes brighter. At 100 a whistling filter plays in tune.']]),
     S('EG', 'Envelope', 'green', 'sec0', 'One ADSR for filter, VCA and pitch. Snappy.', [['ATTACK, DECAY, SUSTAIN, RELEASE', 'Rise; fall; hold; fade.']]),
     S('LFO', 'LFO', 'purple', 'sec0', 'One per strip.', [['WAVE', 'Saw down (or square, EDIT 7), sine, sample & hold.'], ['SPEED', '0.05 to 250 Hz. With clock sync (EDIT 8): a note value, whole to 1/32, triplets too.'], ['PHASE / SPEED', 'Strip 2-4 with SYNC on LFO: locked to the strip above, the knob sets the phase, 0 to 180.']]),
     S('VCA', 'VCA', 'green', 'sec0', 'The strip\'s level.', [['MODE', 'EG: the envelope. Gate: an organ\'s on/off. ON: always open - drones, or filtering EXT.'], ['PAN', 'Spread the strips: wide without chorus.'], ['VOLUME', 'This strip, its own output too.']]),
     S('SYNC, FM', 'Sync and FM', 'red', 'sec1', 'Strips 2-4 listen to the strip above.', [['SYNC: VCO', 'Hard sync to the strip above. Tune this one up for the tearing sound.'], ['SYNC: LFO', 'This LFO locked to the one above.'], ['FM', 'The whole strip above - filter, envelope and all - modulates this one. Left: pitch. Right: cutoff. A short envelope above: plucks and bells.']]),
     S('PLAY', 'Playing them together', 'yellow', 'sec4', 'Strips on the same MIDI channel play together. PLAYMODE says how.', [['M1', 'Unison: all of them on every note. A stack.'], ['M2', 'One after another: every note the next strip. Arpeggios jump around the stereo.'], ['D1, D2', '1+2 and 3+4 as two-oscillator voices: alternating, or duophonic.'], ['P1, P2', 'Four voices, each a different synth. P1 remembers held keys.'], ['TRIG, SELECT / SEQ', 'TRIG plays the strip: SELECT 1-4 a note while held, 5-16 one of twelve sequences (press again to stop).'], ['TRIG LOCK / 440 Hz', 'Strip 1: the TRIG keys locked, or a tuning tone.']]),
     S('EDIT, MIDI CH', 'EDIT and MIDI CH', 'grey', 'sec4', 'The settings behind the panel, all on one page.', [['1-8', 'Per strip: pitch bender, mod wheel to PWM, aftertouch to cutoff, velocity, auto glide, legato, LFO square, LFO clock sync.'], ['MIDI CHANNEL', 'Per strip. Same channel: they play together. Different: four synths.'], ['CLOCK', 'The host\'s tempo, or the internal clock and its tempo.'], ['BEND RANGE, HOT NOISE, VCM, FINISH, MPE', 'The rest.']])],
    [{'icon': 'zoom', 'title': 'Four outputs more', 'text': 'Switch on the outputs Ch 1-4 in your DAW: each strip on its own track. The main output keeps all of it.'},
     {'icon': 'zoom', 'title': 'Section zoom', 'text': 'Switch it on in the <b>?</b>, then click a strip\'s number. <kbd>Esc</kbd> goes back.'}, SIZE, PHONE],
    [{'icon': 'ear', 'warn': True, 'title': 'RESONANCE + FM', 'text': 'Self-oscillating filters and FM from the strip above can scream. Turn down first.'}, LOST, SAVEIT],
    [{'summary': 'One strip, left to right', 'rows': [['VCO (or noise, or EXT)', 'Synced and modulated by the strip above'], ['VCF', '24 dB ladder'], ['VCA', 'EG, Gate or ON'], ['PAN, VOLUME', 'Into the mix, and out on its own']]},
     {'summary': 'On the EDIT page', 'rows': [['FINISH', 'A console at the end: warm lows, creamy mids, a quiet exciter (on)'], ['VCM', 'Each strip its own character, as old analog voices have (50 %)'], ['HOT NOISE', 'The filter\'s faint hiss at high resonance (on)'], ['MPE', 'Each note its own bend, pressure and slide']]}],
    env='adsr', sec_text='Four strips side by side, the programming section on the right.',
    disclaimer='DOPPELKOPF by swtdr34mz. Unofficial and independent - not affiliated with VERMONA / HDB electronic; PERfourMER is their product.')

# ==================================================================================================== BA-55 ===
M['ba-55-vst'] = manual('ba-55-vst', 'BA-55',
    'A monophonic bass machine in the spirit of the Erica Synths Bassline DB-01: one fat voice, a 64-step sequencer with accents, slides and modulation, GROOVE drums with a sidechain pump, a filterbank FX and a reverb. Low end first.',
    'Hi. I\'m <b>P0TI</b>. BA-55. A bass machine. It moves air. I move nothing. I\'m a knob.',
    [{'no': 'STEP 1', 'title': 'Load it', 'text': 'Put BA-55 on an instrument track. It\'s under the maker <b>swtdr34mz</b>.'},
     {'no': 'STEP 2', 'title': 'Pick a patch', 'text': 'Bottom left: <kbd>&lt;</kbd> <kbd>&gt;</kbd>. 16 of them. Each brings its own pattern and groove.', 'img': 'patch'},
     {'no': 'STEP 3', 'title': 'Press play', 'text': 'Start your DAW. The sequencer follows it. Or play keys: BA-55 is a mono synth too. That\'s it. I\'ll be here, not playing.'}],
    [S('VOICE', 'The voice', 'orange', 'voice', 'One oscillator, a sub and noise, an FM oscillator, a drive.', [
        ['DRIVE', 'Saturation before the filter. Up: dirty. Further: dirtier.'], ['DETUNE', 'A second oscillator, detuned. Fat, then wobbly.'],
        ['FM LVL', 'The FM oscillator into the main one: grit, bells, growl.'], ['SUB LVL', 'An octave down. The fundament.'], ['NOISE LVL', 'Hiss into the mix. Hats, breath, air.'],
        ['Wave toggle', 'Square, saw, triangle.']]),
     S('CENTER', 'Envelopes, display, encoders', 'cyan', 'center', 'In the middle.', [
        ['VCA ENV', 'How long a note rings.'], ['VCF ENV', 'How fast the filter closes. Short: the acid blip.'],
        ['Filter toggle', 'LP: the classic. BP: thin and nasal.'], ['Display', 'Tempo, values, modes.'],
        ['SELECT/GATE', 'Picks the step; in a mode: its value. Gate length of the step.'], ['BACK/NOTE', 'The step\'s note.']]),
     S('FILTER', 'Filter and LFO', 'purple', 'filter', 'Where acid lives.', [
        ['CUTOFF', 'Open, close. It glides now: no zipper.'], ['RESONANCE', 'Up: it screams. Accents make it scream more.'],
        ['ENV LVL', 'How far the envelope opens the filter.'], ['LFO RATE, LFO LVL', 'Speed and depth of the LFO on the filter.']]),
     S('SEQUENCER', 'The sequencer', 'green', 'seq', '64 steps, four bars of 16. SHIFT + a step key: a mode.', [
        ['Step keys', 'A step on or off; in a mode: that mode for the step.'],
        ['ACC, SLIDE, MOD, PITCH ENV', 'Accent (louder, sharper), slide (glide into the next note), modulation, a pitch drop per step.'],
        ['LAST STEP, PLAY MODE', 'The pattern\'s length; forward, backward, ping-pong, random.'],
        ['TRANSP, SCALE', 'Transpose; a scale the notes snap to.'], ['ARPEGG, LFO, RND PATT', 'Arpeggiator, LFO settings, a random pattern.'],
        ['CLEAR, COPY, PASTE', 'Steps and bars.'], ['BANK, PATTERN', 'Pick another pattern.'],
        ['BAR ◀ ▶, -1 OCT, +1 OCT', 'Which bar you edit; the octave.'], ['REC, PLAY/STOP', 'Record from your keys; start and stop when the DAW is stopped.']]),
     S('PATCH', 'Patches', 'grey', 'patch', 'The strip at the bottom.', [
        ['&lt; &gt;', 'Previous, next.'], ['SAVE, LOAD', 'Patch files: sound, pattern and groove in one file (Documents / BA-55 / Patches).'], ['INIT', 'A plain start.']]),
     S('LFO + OUT', 'LFO and output', 'cyan', 'lfo', 'The LFO\'s shape, and what leaves the box.', [
        ['SHAPE, SYNC, RESET', 'The wave; free or synced to the tempo; restart on each note.'], ['GLIDE', 'Slide time.'],
        ['SHUFFLE', 'Swing for the sequencer.'], ['WEIGHT', 'More low end under the bass.'],
        ['EXCITE', 'Overtones from the lows: the bass reads on laptop and phone speakers.'], ['VOLUME', 'Everything.']]),
     S('GROOVE', 'The drums', 'red', 'groove', 'A drum machine that plays along. The LXR engine of OpenElixir-02.', [
        ['ON', 'Drums on or off.'], ['STYLE', 'The beat.'], ['KICK, DRUMS, HATS', 'Their levels.'],
        ['PUMP, RELEASE', 'The bass ducks under the kick: how much, how fast it comes back.'], ['TUNE', 'The drums\' pitch.'], ['VAR', 'Variation.']]),
     S('FX', 'Filterbank and reverb', 'orange', 'fx', 'Twelve filterbank effects, then a reverb.', [
        ['FX, AMOUNT, MOTION', 'Which effect, how much, how it moves.'], ['REVERB', 'Its level.'],
        ['FILTER, MOD, DRIVE', 'The reverb\'s colour, movement and dirt.'], ['DUCK', 'The reverb steps aside while the bass plays.']])],
    [{'icon': 'seq', 'title': 'DAW sync', 'text': 'Play in the DAW: the sequencer follows its tempo and position. Stopped: PLAY/STOP runs it on its own clock.'},
     {'icon': 'knob', 'title': 'Acid', 'text': 'RESONANCE up, VCF ENV short, ACC and SLIDE on a few steps. You know the rest. I know it too. I\'ve never heard it.'},
     {'icon': 'cc', 'title': 'Keys', 'text': 'MIDI notes play the voice; with REC on, they go into the steps.'}, ZOOM, SIZE],
    [{'icon': 'ear', 'warn': True, 'title': 'Low end, resonance, drive', 'text': 'It gets loud down there. A limiter sits at the end. Your speakers have cones. Your ears have one pair.'}, LOST, SAVEIT],
    [{'summary': 'Factory patches', 'rows': [['ACIDLIN, SQRACID, PSYROLL', 'Acid, square acid, psy'], ['DRONE, SWARM, WOBBLER', 'Long and moving'], ['DIRTY, ROLLER, FMGRIT', 'Driven, rolling, FM'], ['BPZAP, BOOMKCK, NOIZHAT', 'The voice as a zap, a kick, a hat'], ['MODTRAK, RANDOM, PROBPAT', 'Modulation, random, probability']]},
     {'summary': 'MIDI', 'rows': [['Notes', 'The voice (mono)'], ['Pitch bend', 'The voice'], ['Right-click a knob', 'MIDI learn, automation']]}],
    env=None, cc74=False, disclaimer='BA-55 by swtdr34mz. Unofficial and independent: not made, endorsed or supported by Erica Synths. GROOVE drums: OpenElixir-02 LXR engine (GPL-3.0).')

# ================================================================================================== SAUNA ===
M['sauna'] = manual('sauna', 'SAUNA',
    'A physical modelling synth in the spirit of the Erica Synths Steampipe: steam blown into a pipe with feedback, four exciters (steam, reed, jet, lips), a bell, MPE, and the REVERBERATOR for huge halls.',
    'Hi. I\'m <b>P0TI</b>. This one has no oscillators. It blows hot air into a pipe until the pipe starts to sing. Like a meeting. Only it sounds good.',
    [{'no': 'STEP 1', 'title': 'Load it', 'text': 'Put SAUNA on an instrument track. It\'s under the maker <b>swtdr34mz</b>.'},
     {'no': 'STEP 2', 'title': 'Pick a sound', 'text': 'Turn <b>PROGRAM</b> or click the display for the list. It opens with <b>KESSELDRUCK</b>; <b>Init</b> is the blank start.', 'img': 'head'},
     {'no': 'STEP 3', 'title': 'Change the exciter', 'text': 'Turn <b>EXCITER</b>: STEAM, REED, JET or LIPS. Same pipe, a different mouth. Try LIPS on a bass note. Brass. From a knob. Respect.', 'img': 'head'}],
    [S('ENVELOPE', 'Envelope', 'orange', 'envelope', 'How the steam comes and goes: how hard you blow over time.', [
        ['ATTACK', 'How long the steam takes to fade in.'], ['DECAY', 'How fast the steam falls to SUSTAIN after the attack.'],
        ['SUSTAIN', 'The steam\'s level while the key is held.'], ['RELEASE', 'How long the steam takes to fade after the key.'],
        ['KEYTRACK', 'Higher notes: shorter times.'], ['VELOCITY', 'How much playing harder blows harder.'],
        ['LEGATO', 'Bound notes do not restart the envelope (MONO, UNISON).']]),
     S('GENERATOR', 'Generator', 'yellow', 'generator', 'The steam itself: steady air pressure and breath noise, through a small filter.', [
        ['DC/NOISE', 'Air pressure against breath noise.'], ['CUTOFF', 'The breath noise\'s low-pass.'],
        ['RESONANCE', 'The noise filter\'s resonance (2-pole only).'], ['KEYTRACK', 'Higher notes: a brighter noise filter.'], ['ENV AMT', 'How far the envelope opens the noise filter.'],
        ['GAIN', 'How hard the steam blows.'], ['MPE', 'One note per channel: bend, pressure and slide per note.'], ['1-POLE', 'A gentler noise filter (no resonance).']]),
     S('PIPE', 'Feedback, saturation, patch', 'red', 'pipe', 'The pipe: a delay that feeds back into itself. Its length is the note.', [
        ['PUSH', 'The steam pushed or pulled by what is in the pipe: this makes it oscillate.'],
        ['DECAY', 'How long the pipe rings while the key is held.'], ['RELEASE', 'How long it rings after the key.'],
        ['SOFT / HARD', 'The saturator in the pipe: round or edgy.'], ['SYMMETRY', 'Bends the saturator out of shape: even harmonics, growl.'],
        ['VOLUME', 'The patch\'s level.']]),
     S('DELAY BOX', 'Delay box', 'teal', 'delaybox', 'The pipe\'s length and shape.', [
        ['TUNE, FINE', 'The pipe\'s pitch in semitones; and a hair beside.'], ['HARMONICS', 'Stiffness in the pipe: the overtones drift away from the note, metal and bells.'],
        ['SPLIT', 'Splits the pipe in two with a second length: two notes from one breath.'], ['SPLITPOINT', 'Where the pipe splits.'],
        ['POLARITY', 'The return arrives inverted: the pipe sounds an octave lower and hollow, like a clarinet.'],
        ['PLAY', 'Holds a C3 without a keyboard.'], ['AUTO TUNE', 'The TUNE key: the pipe listens to itself and stays in tune when the filters pull it.']]),
     S('REVERBERATOR', 'Reverberator', 'purple', 'reverb', 'A big plate hall, from a room to forty-five seconds of sky.', [
        ['MIX', 'Dry to wet.'], ['SIZE', 'From a room to a cathedral.'], ['BASS, TREBLE', 'The hall\'s lows; its highs.'],
        ['SPIN', 'Slow movement in the tail: lush, never static.'], ['SPREAD', 'How wide the voices sit.'], ['MASTER VOLUME', 'Everything.']]),
     S('FILTER', 'Filter and voice', 'green', 'filtervoice', 'Two filters inside the pipe, and how the voices play.', [
        ['HIGHPASS, LOWPASS', 'In the loop: thin the pipe; darken it. They also pull the pitch a little (AUTO TUNE fixes that).'],
        ['DRIFT', 'Every voice drifts a little, like breath.'], ['GLIDE T', 'How long a glide takes.'], ['GLIDE', 'Notes slide into each other.'],
        ['MODE', 'POLY, MONO or UNISON.']]),
     S('LFO', 'LFO', 'blue', 'lfo', 'One slow wobble, with a destination of its own.', [
        ['LFO SELECT', 'What the LFO moves (the LEDs show it).'], ['SYNC', 'The speed locks to your DAW\'s tempo.'],
        ['DELAY', 'How long after the key it starts.'], ['SPEED', 'How fast.'], ['SHAPE', 'Sine to square to random.'], ['AMOUNT', 'How much.']]),
     S('STUDIO', 'The STUDIO page', 'pink', 'head', 'Press <b>STUDIO</b>: everything the original hides behind menus, plus the new realism.', [
        ['STEAM, REED, JET, LIPS', 'The exciter: plain steam; a clarinet reed; a flute\'s air jet; brass lips.'],
        ['EMBOUCHURE', 'How the mouth sits: for LIPS the register, for JET the overblow, for REED the bite.'],
        ['BELL', 'A brass bell at the end: brighter and louder.'], ['BRASSINESS', 'Blow harder and the pipe gets brighter, like a real trumpet.'],
        ['CHIFF', 'A breath click at the start of every note.'], ['DIFFUSION', 'Air scattering off the pipe\'s walls.'],
        ['DECAY KEYTRK', 'High notes ring shorter.'], ['HP COMP, LP COMP', 'How much AUTO TUNE corrects each filter.'],
        ['VIBRATO, VIB RATE', 'A player\'s vibrato: how deep; how fast.'], ['BEND, MPE BEND', 'Pitch bend range; per note with MPE.'],
        ['WHEEL, PRESSURE, BREATH, SLIDE', 'The four expression sources of the matrix.'],
        ['STEAM, PITCH, LOWPASS, HIGHPASS, REVERB, EMBOUCH', 'Where each source goes: one knob per crossing.']])],
    [ZOOM, SIZE, {'icon': 'cc', 'title': 'MPE and breath', 'text': 'Pressure blows harder, slide moves the embouchure, a breath controller (CC 2) breathes. Bring your expressive controller.'},
     {'icon': 'save', 'title': 'Your sounds', 'text': 'Click the display: save your own, open the folder, import. They survive every update.'}],
    [{'icon': 'ear', 'warn': True, 'title': 'PUSH, SATURATION, big halls', 'text': 'A pipe can scream. A guard keeps it under -3 dBFS and rides the harsh highs. Your ears still deserve better.'},
     {'icon': 'clock', 'warn': True, 'title': 'DECAY at full', 'text': 'The pipe rings almost forever. Like me, but in tune.'}, LOST, SAVEIT],
    [{'summary': 'How the pipe works', 'rows': [['Steam', 'Pressure and noise from the GENERATOR, shaped by the envelope'], ['Pipe', 'A delay line feeding back: its length is the pitch'], ['Exciter', 'The mouth where steam and pipe meet: reed, jet and lips each have their own physics'], ['Oversampling', 'Every voice runs at twice the rate: smooth, soft and detailed']]},
     {'summary': 'The SIGNATURE sounds', 'rows': [['KESSELDRUCK', 'LIPS bass with glide'], ['HOT STONES', 'A split, bell-like poly'], ['AUFGUSS', 'A slow steam pad in a huge hall']]}],
    concept={'nav': 'The idea', 'title': 'Steam, pipe, mouth', 'text': 'There are no oscillators. The <b>GENERATOR</b> blows steam, the <b>pipe</b> feeds it back to itself, and the <b>exciter</b> is the mouth between them. When the feedback is strong enough, the pipe starts to sing. Its length is the note.',
             'cards': [{'l': 'STEAM', 'small': 'the breath', 'c': C['yellow']}, {'l': 'PIPE', 'small': 'the note', 'c': C['red']}, {'l': 'MOUTH', 'small': 'the exciter', 'c': C['pink']}, {'l': 'HALL', 'small': 'the space', 'c': C['purple']}],
             'signs': [{'icon': 'knob', 'title': 'PUSH', 'text': 'Turn it up until the pipe oscillates. Then a bit back. That\'s the sweet spot.'}, {'icon': 'ear', 'title': 'Listen', 'text': 'Small moves, big changes. It reacts like a real instrument.'}],
             'say': 'Physics, but it sounds nice. I didn\'t know that was allowed.'},
    env='adsr', cc74=False,
    sec_text='Envelope and generator on top left, feedback, saturation and patch in the middle, the delay box below, filter, voice and LFO at the bottom, display and REVERBERATOR on the right.',
    disclaimer='SAUNA by swtdr34mz. Unofficial and independent: not made, endorsed or supported by Erica Synths.')

if __name__ == '__main__':
    os.makedirs('/tmp/man/json', exist_ok=True)
    for slug in (sys.argv[1:] or list(M)):
        json.dump(M[slug], open(f'/tmp/man/json/{slug}.json', 'w'), indent=1)
        print('json', slug)
