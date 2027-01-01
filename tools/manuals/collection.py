#!/usr/bin/env python3
"""The manuals of the D4WN COLLECTION (twenty effects, one panel): the words, the pictures and the cards.
   collection.json holds what the plugins say themselves (knobs, tooltips, programs); P0TI's lines are here.
     collection.py pictures <slug> <easy.png> <pro.png> <outdir>     the manual's pictures out of two panel pictures (1100 x 601 or larger)
     collection.py json <slug>                                       /tmp/man/json/<slug>.json for gen2.py
     collection.py card <slug>                                       the homepage card"""
import json, os, sys
D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'collection.json'), encoding='utf-8'))
PACKS = [['klebstoff', 'blutdruck', 'schlafwagen', 'gewaltenteilung', 'faustschlag', 'endstation'],
         ['hellseher', 'zahnarzt', 'schattenmann', 'glanzstueck'],
         ['fettnapf', 'bandsalat', 'wachhund', 'tiefgarage'],
         ['tuersteher', 'breitwand', 'doppelgaenger', 'karussell', 'luftpumpe', 'schluckauf']]
# built on the same panel later, not one of the twenty: slug -> its pack's colour
EXTRA = {'mutprobe': 3}
COLOR = ['yellow', 'cyan', 'red', 'pink']
PACK = {**{s: i for i, p in enumerate(PACKS) for s in p}, **EXTRA}
# slug: (what the name means, P0TI's hello, the safety rule that is only this one's, the card's text)
W = {
 'klebstoff': ('glue', 'Klebstoff: glue. It sticks your mix together. I\'ve been stuck to this panel for years, nobody called it mixing.',
   ('Too much glue', 'More than 6 dB on a whole mix and it stops breathing. PUMP is on purpose. Panic is not.'),
   'Bus compressor that glues a mix or a drum bus together: one knob from HOLD to PUMP, ratios of 2:1, 4:1 and 10:1, AUTO release and a low cut so the kick doesn\'t duck the rest. Threads of glue on the display show how hard it pulls.'),
 'blutdruck': ('blood pressure', 'Blutdruck: blood pressure. Yours goes up at deadlines, mine when somebody writes "just turn the knob".',
   ('ALL IN', 'Every ratio button at once. Wild, dirty, wonderful on room microphones. On a lullaby: less so.'),
   'Fast FET compressor for snare, bass and voices: it grabs in 0.02 ms, goes from a firm 4:1 to ALL IN with every button pushed at once, and adds as much transistor GRIT as you like. A doctor\'s gauge shows the pressure.'),
 'schlafwagen': ('sleeping car', 'Schlafwagen: a sleeping car. The slowest compressor I know. Finally somebody at my speed.',
   ('Not for drums', 'It reacts like a lamp warming up. Give it voices, basses and pads. Drums are over before it looks up.'),
   'Slow opto compressor with a tube behind it, for voices, bass and pads: one knob for PEAK REDUCTION, TUBE from warm to dirty, EMPHASIS against sharp voices, and a MEMORY that lets go more slowly the longer it was pressed.'),
 'gewaltenteilung': ('separation of powers', 'Gewaltenteilung: separation of powers. Three bands, none may rule alone. A knob for each. Democracy with knobs. I\'m moved.',
   ('DEPTH at 100 %', 'Everything forward, all the time. Great for a drop. Tiring for an album.'),
   'Three-band compressor that works from both sides: DOWN pushes loud parts down, UP lifts quiet parts up, for low, mid and high separately. DEPTH scales it all without phase tricks, and silence stays silence: no noise floor comes up.'),
 'faustschlag': ('punch', 'Faustschlag: a punch. With a fist. Which you have. And I don\'t. Moving on.',
   ('Mind the peaks', 'More PUNCH means higher peaks. CLIP (PRO) catches them, so the drum gets louder without going over.'),
   'Transient designer for drums and anything that hits: PUNCH makes the hit harder or softer, SUSTAIN stretches or dries the tail, at any level and without a threshold. FOCUS lets it hear only the snare, CLIP catches the new peaks.'),
 'endstation': ('last stop', 'Endstation: last stop, all change please. The final plugin of the mix. I know the feeling of being last.',
   ('Loud is not a genre', 'Two to four dB of gain reduction is healthy. After that you\'re just making it flat.'),
   'The last stop of your mix: a clipper takes the shortest peaks, a true-peak limiter with adjustable look-ahead holds the ceiling even between the samples, and a meter shows the loudness in LUFS. With dither for the final bounce.'),
 'hellseher': ('fortune teller', 'Hellseher: a fortune teller. It knows what your mix needs before you do. I knew you\'d open this manual. Same gift.',
   ('If you hear it working', 'Then it\'s too much. Compare with MIX.'),
   'Equalizer that listens and moves all the time: RECOVER lifts what is buried under its neighbours, TAME takes back what sticks out, BRIGHTEN tilts the whole target. SPEED fits it to a mix or a voice, a crystal ball shows every move.'),
 'zahnarzt': ('dentist', 'Zahnarzt: the dentist. It finds what hurts and drills. This won\'t hurt a bit. That\'s what they told me, too.',
   ('Don\'t drill everything', 'Peaks are also character. Turn DEPTH until the pain stops, then back a little.'),
   'Finds the resonances that hurt and takes exactly those down: DEPTH, SHARPNESS, and a focus range so the rest stays untouched, plus a de-esser measured against the voice itself. On the display every drill sits on its tooth.'),
 'schattenmann': ('the man in the shadows', 'Schattenmann: the man in the shadows. He follows every note you play. It\'s an EQ. Probably.',
   ('One note at a time', 'AUDIO follows single notes. For chords, or to be exact, send it MIDI: SOURCE in PRO.'),
   'EQ band that follows the note you play: a bass gets the same weight on every note, a voice keeps its body. It tracks the fundamental or one of its harmonics from the audio itself or from MIDI, and it never jumps around when unsure.'),
 'glanzstueck': ('showpiece', 'Glanzstück: a showpiece. It shines. I was shiny once. Then came the dust and the fingerprints.',
   ('A little goes a long way', 'Turn SHINE until you notice it, then back a little. Your ears get used to bright very quickly.'),
   'Exciter that stays clean: WARMTH, PRESENCE and AIR lift the detail that is there already, most where it is quiet, never the noise. A few new harmonics are made tone by tone, so a chord stays a chord: no distortion, no hiss.'),
 'fettnapf': ('putting your foot in it', 'Fettnapf: a bowl of fat. Germans step into it when they say the wrong thing. This one you should step into.',
   ('FAT + INPUT', 'Both all the way up is a sound. It\'s just not every sound.'),
   'Input channel that makes everything bigger: one knob called FAT brings a tube, a transformer, a low bump and air all together, or set each one yourself. The lowest octave never touches the tube, so a sub stays a sub.'),
 'bandsalat': ('tangled tape', 'Bandsalat: tape salad. When the machine eats the cassette. If you\'re too young for this: ask somebody with grey hair and a pencil.',
   ('DROPOUTS', 'The sound goes away for a moment now and then. That\'s the feature. Your cable is fine.'),
   'Tape machine on its last legs: WOW and FLUTTER bend the pitch, DROPOUTS lose contact now and then, AGE takes the shine and CRUNCH drives the tape. HISS stops when the music stops, and halfway on MIX the wow becomes a chorus.'),
 'wachhund': ('watchdog', 'Wachhund: a watchdog. Three filters with teeth. He only wants to play. They always say that.',
   ('BITE and RESO at full', 'He howls, but he never clips: he\'s on a leash. Your speakers may still want to be asked.'),
   'Three resonant filters side by side that follow what you play: LOW, BAND and HIGH are the teeth, FOLLOW moves them with the level, BITE makes them snap. The howling is kept on a leash, so it screams without ever breaking up.'),
 'tiefgarage': ('underground car park', 'Tiefgarage: an underground car park. Two levels below your note. Bad reception, great bass.',
   ('DEEP', 'Two octaves down there are frequencies your neighbours feel and you don\'t hear. Go easy.'),
   'Adds a clean sine one octave below what is playing and another one below that, tuned to the note and tight. DRIVE makes it audible on small speakers, MONO BELOW keeps the low end in the middle. For kicks, basses and single notes.'),
 'tuersteher': ('bouncer', 'Türsteher: the bouncer. Sixteen steps, and he decides who gets in. I never got in. No shoes.',
   ('Nothing gets through?', 'Look at THRESHOLD first, then at the steps. The guest list is empty more often than you think.'),
   'Gate with a guest list: sixteen steps in time with the song open and close the door, with ATTACK, HOLD and RELEASE from soft to hard, SWING, and a FLOOR for what is still heard outside. A THRESHOLD keeps the quiet guests out.'),
 'breitwand': ('widescreen', 'Breitwand: widescreen. Your sound goes to the cinema. I\'d come along, but somebody would have to carry me.',
   ('Bass and width', 'LOW at 100 % leaves the bass as it is. For a kick or a sub turn it down: clubs are mono down there.'),
   'Stereo width for each of four bands: what is wide already gets wider, and a mono sound gets sides of its own, made from its middle. The new sides cancel exactly in mono, so nothing goes missing on a phone or in a club.'),
 'doppelgaenger': ('double', 'Doppelgänger: somebody who looks exactly like you. I met mine once. He was on a cheaper plugin.',
   ('DRIFT', 'More DRIFT, more human. Also more out of tune. That\'s what human means.'),
   'Ensemble chorus that turns one voice into a crowd: DOUBLE brings in up to four more players on each side, one after the other, DRIFT lets everybody wander off on their own, SPREAD places them. The bass stays firm below LOW CUT.'),
 'karussell': ('merry-go-round', 'Karussell: a merry-go-round. A phaser and a flanger, round and round. I turn too. Nobody pays for a ticket.',
   ('FEEDBACK', 'Far out it starts to whistle a tune of its own. Nice on a pad, less nice as a surprise.'),
   'Phaser and flanger on one merry-go-round, each at its own speed: slow swirl, jet, or both at once in a pattern that never quite repeats. FEEDBACK goes from hollow to metallic, and the display shows the notches they cut.'),
 'luftpumpe': ('air pump', 'Luftpumpe: an air pump. In. Out. In. Out. It breathes. More than I ever get to.',
   ('No kick needed', 'It pumps with the song\'s clock. If your kick isn\'t on every beat, let its MIDI notes start the curve (TRIGGER).'),
   'The pump of a sidechain without a sidechain: draw the curve with sixteen points on a smooth line, and it moves the volume in time with the song or with every MIDI note. LOW ONLY ducks just the bass. No edges, no clicks.'),
 'mutprobe': ('a test of courage', 'Mutprobe: a test of courage. Turn the big knob. Go on. I\'ll wait here. I always do.',
   ('MUT at full', 'The two filters start bending each other. That\'s the test. LOW on KEEP saves the kick, nobody saves you.'),
   'Dirty stereo filter with a pattern that mutates: sixteen steps drawn as a strand of DNA, and EVOLVE changes a few of them every round. MUT makes the two filters bend each other, LOW KEEP leads the kick past it all. At home on drums and bass.'),
 'schluckauf': ('hiccups', 'Schluckauf: hiccups. Hold your breath, drink water upside down. Or put it on the drums and call it a style.',
   ('CHANCE at 100 %', 'Then something happens all the time. Somewhere round 30 % people think you did it by hand.'),
   'Hiccups in time with the song: slices stutter, climb in pitch, run backwards or stop like a tape, and CHANCE decides when. The same place in the song always hiccups the same way, and every cut is a crossfade: no clicks.'),
}
def nice(k): return k
def entry(slug, manual, S):
    d, (means, hello, rule, card) = D[slug], W[slug]; name = d['name']; col = COLOR[PACK[slug]]
    big = [[d['big'], d['tips'][d['big']]]] if d['big'] else []
    easy = big + [[k, d['tips'][k]] for k in d['easy']]; shown = {k for k, _ in easy}
    pro = [[k, d['tips'][k]] for k in d['pro'] if k not in shown]
    steps = [{'no': f'STEP {i + 1}', 'title': t, 'text': x.replace('(maker swtdr34mz)', '(an <b>effect slot</b>; the maker is <b>swtdr34mz</b>)')} for i, (t, x) in enumerate(zip(['Load it', 'Turn', 'Fine-tune'], d['steps']))]
    secs = [S('DISPLAY', 'The display', col, 'display', 'It shows what is happening, live.', [['DISPLAY', d['tips']['DISPLAY']]]),
            S('CONTROLS', 'The controls', col, 'knobs', 'What you need, and nothing else.', easy + ([['STEP', d['tips']['STEP']]] if 'STEP' in d['tips'] else []))]
    if pro: secs.append(S('PRO', 'PRO', 'grey', 'pro', 'Press PRO: every control. The same sound, only more knobs.', pro))
    how = [{'summary': 'How it works', 'rows': [[name, x] for x in d['text'][1:]]}] if len(d['text']) > 1 else []
    return manual(slug, name, d['text'][0] + (' Made for D4WN, and on its own in any DAW.' if slug in EXTRA else ' Part of the D4WN COLLECTION: twenty effects made for D4WN, each one also on its own in any DAW.') + f' {name} is German for {means}.',
        'Hi. I\'m <b>P0TI</b>. ' + hello, steps, secs,
        [{'icon': 'hand', 'title': 'Learn it to a knob', 'text': 'Right-click any control: <b>MIDI Learn</b>, or your DAW\'s own menu.'},
         {'icon': 'save', 'title': 'Presets', 'text': 'Click the name in the top bar: the list, SAVE and the folder. Your own ones are files you can share.'},
         {'icon': 'resize', 'title': 'Any size', 'text': 'Drag the window\'s corner. The size is remembered.'}],
        [{'icon': 'ear', 'warn': True, 'title': rule[0], 'text': rule[1]},
         {'icon': 'hand', 'title': 'Lost?', 'text': 'Load INIT, or double-click a knob: back to the start. I wish I had one of those.'}],
        how + [{'summary': 'The programs', 'rows': [['INIT', 'A good place to start']] + [[p, 'SIGNATURE: a sound to learn from. Load it and look at the knobs'] for p in d['presets']]}],
        env=None, cc74=False, sec_text='A display, a few knobs, and PRO for the rest.' + ('' if slug in EXTRA else ' That\'s all twenty of them.'),
        sec_say='Few knobs. On purpose. Less work for me, and I didn\'t even have to ask.')
def words(slug):
    """the same frame as every manual: manual() and S() out of content.py (only its head: the rest needs other plugins' files)"""
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'content.py'), encoding='utf-8').read(); g = {}
    exec(src[:src.index('\nM = {}')], g)
    os.makedirs('/tmp/man/json', exist_ok=True); json.dump(entry(slug, g['manual'], g['S']), open(f'/tmp/man/json/{slug}.json', 'w'), indent=1)
def card(slug):
    d = D[slug]; F = d['file']; t = W[slug][3]; assert 195 <= len(t) <= 256, (slug, len(t))
    A = {'yellow': 'dynamics', 'cyan': 'eq', 'red': 'dirt', 'pink': 'space'}[COLOR[PACK[slug]]]
    b = 'https://github.com/swtdr34mz-afk/' + F + '/releases/latest'
    return f'''    <article class="card" data-repo="{F}" data-cat="fx" data-pack="{A}">
      <div class="shot"><img src="img/{slug}.jpg?v=v1.0" alt="{d['name']} plugin panel" loading="lazy"></div>
      <div class="body">
        <h3>{d['name']}<span class="vers"><span class="ver" data-ver>v1.0</span></span></h3>
        <p>{t}</p>
        <div class="tags"><span>VST3</span><span>AU</span><span>LV2</span><span>STANDALONE</span><span>WIN</span><span>MAC</span><span>LINUX</span></div>
        <div class="actions">
          <a class="btn solid" href="{b}" target="_blank" rel="noopener">&darr; Windows</a>
          <a class="btn solid" href="{b}" target="_blank" rel="noopener">&darr; Mac</a>
          <a class="btn ghost" href="manuals/{slug}/">Manual</a>
        </div>
      </div>
    </article>
'''
def pictures(slug, easy, pro, out):
    from PIL import Image
    os.makedirs(out, exist_ok=True); a, b = Image.open(easy).convert('RGB'), Image.open(pro).convert('RGB'); W_, H_ = a.size
    def save(im, n): im.save(f'{out}/{n}.webp', 'WEBP', quality=86)
    save(a, 'full'); lay = D[slug]['lay'] + 1
    # the one grid of the collection (fx/FxLayout.h), as fractions of the panel: display / knob row
    x0, x1 = {1: (.05, .95), 2: (.05, .69), 3: (.05, .95), 4: (.30, .985), 5: (.05, .95)}[lay]
    save(a.crop((int(x0 * W_), int(.155 * H_), int(x1 * W_), int(.575 * H_))), 'display')
    for im, n in ((a, 'knobs'), (b, 'pro')): save(im.crop((int(.03 * W_), int(.155 * H_ if D[slug]['big'] and n == 'knobs' else .58 * H_), int(.97 * W_), int(.90 * H_))), n)
if __name__ == '__main__':
    if sys.argv[1] == 'card': print(card(sys.argv[2]))
    elif sys.argv[1] == 'json': words(sys.argv[2])
    elif sys.argv[1] == 'pictures': pictures(*sys.argv[2:6])
