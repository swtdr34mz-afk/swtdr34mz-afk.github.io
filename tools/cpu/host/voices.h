/* CpuHost <plugin.vst3> <label> voices "1,4,8,16" [Name=text|max ...]
 * What the sound costs with that many keys held (percent of one core at 48 kHz, 512 samples), no window open.
 *   init: as the plugin opens; q: the same at the cheapest and the dearest QUALITY; prog: the first programs with the most keys;
 *   top: the dearest of them with every number of keys. Each number: the middle one of three runs of one second. */
#pragma once
static juce::AudioProcessorParameter *param(juce::AudioProcessor &p, const juce::String &name)
{
    for (auto *q : p.getParameters()) if (q->getName(64).trim().equalsIgnoreCase(name)) return q;
    return nullptr;
}
struct Voices {
    Bench &b; juce::AudioProcessor &p;
    float peak = 0; int chans = 1;
    double block() { b.buf.clear(); juce::MidiBuffer m; m.swapWith(midi); double t = now(); p.processBlock(b.buf, m); t = now() - t; peak = 0; for (int c = 0; c < juce::jmin(2, b.buf.getNumChannels()); c++) peak = juce::jmax(peak, b.buf.getMagnitude(c, 0, 512)); return t; }
    juce::MidiBuffer midi;
    void quiet() { midi.clear(); for (int c = 1; c <= chans; c++) for (int k = 0; k < 128; k++) midi.addEvent(juce::MidiMessage::noteOff(c, k), 0); midi.addEvent(juce::MidiMessage::controllerEvent(1, 64, 0), 0);
        block(); midi.addEvent(juce::MidiMessage::allNotesOff(1), 0); int calm = 0; for (int i = 0; i < 1400 && calm < 40; i++) { block(); calm = peak < 1e-4f ? calm + 1 : 0; } }
    struct R { double mean, worst; float level; };
    R run(int n)
    {
        std::vector<R> r;
        for (int k = 0; k < 3; k++) {
            quiet();
            const int lo = n > 40 ? 24 : 36, span = n > 40 ? 78 : 54; std::vector<int> used;
            for (int i = 0; i < n; i++) { int key = n == 1 ? 57 : lo + (int)std::lround((double)i * span / (n - 1)); midi.addEvent(juce::MidiMessage::noteOn(1 + i % chans, key, (juce::uint8)100), juce::jmin(511, i)); }
            for (int i = 0; i < 6; i++) block();
            std::vector<double> t; float lv = 0; for (int i = 0; i < 94; i++) { t.push_back(block()); lv = juce::jmax(lv, peak); }
            std::sort(t.begin(), t.end()); double s = 0; for (int i = 0; i < 90; i++) s += t[(size_t)i];   /* (four of 94 left out: the machine's own hiccups) */
            r.push_back({ s / 90 / (512 / 48000.0) * 100, t[89] / (512 / 48000.0) * 100, lv });
        }
        std::sort(r.begin(), r.end(), [](const R &a, const R &c) { return a.mean < c.mean; });
        return r[1];
    }
};
static juce::String esc(juce::String s) { return "\"" + s.replace("\\", "").replace("\"", "'").trim() + "\""; }
static juce::String num(double v) { return juce::String(v, 2); }
static void voicesMode(Bench &b, int argc, char **argv)
{
    auto &p = *b.p; Voices v { b, p };
    /* sampled instruments read their files in the background */
    for (int i = 0; i < 40; i++) { b.blocks(4); loop(100); }
    juce::StringArray sets, notes; notes.addTokens(argv[4], ",", ""); juce::String said;
    for (int i = 5; i < argc; i++) {
        const auto a = juce::String::fromUTF8(argv[i]).replace("_", " "); const auto name = a.upToFirstOccurrenceOf("=", false, false), val = a.fromFirstOccurrenceOf("=", false, false);
        if (name == "chan") { v.chans = juce::jlimit(1, 16, val.getIntValue()); continue; }
        if (auto *q = param(p, name)) { const auto was = q->getCurrentValueAsText(); q->setValueNotifyingHost(val == "max" ? 1.0f : val == "min" ? 0.0f : val.startsWith("#") ? val.substring(1).getFloatValue() : q->getValueForText(val)); b.blocks(8); loop(60);
            said << (said.isEmpty() ? "" : ",") << esc(name) << ":[" << esc(was) << "," << esc(q->getCurrentValueAsText()) << "]"; }
        else said << (said.isEmpty() ? "" : ",") << esc(name) << ":null";
    }
    const int top = notes[notes.size() - 1].getIntValue();
    auto series = [&](double *last = nullptr) { juce::String o; for (auto &n : notes) { auto r = v.run(n.getIntValue()); o << (o.isEmpty() ? "" : ",") << "\"" << n << "\":[" << num(r.mean) << "," << num(r.worst) << "," << juce::String(r.level, 4) << "]"; if (last) *last = r.mean; } return "{" + o + "}"; };
    juce::String out; out << "{\"label\":" << esc(argv[2]) << ",\"version\":" << esc(b.version) << ",\"latency\":" << p.getLatencySamples() << ",\"set\":{" << said << "}";
    v.quiet(); double s = 0; for (int i = 0; i < 200; i++) s += v.block(); out << ",\"silent\":" << num(s / 200 / (512 / 48000.0) * 100);
    out << ",\"init\":" << series();
    for (auto *name : { "Quality", "Oversampling", "Oversample" }) if (auto *q = param(p, name)) {
        const float was = q->getValue(); out << ",\"quality\":{\"is\":" << esc(q->getCurrentValueAsText());
        for (float x : { 0.0f, 1.0f }) { q->setValueNotifyingHost(x); b.blocks(8); loop(80); out << "," << esc((x < 0.5f ? "lo " : "hi ") + q->getCurrentValueAsText()) << ":" << num(v.run(top).mean); }
        out << "}"; q->setValueNotifyingHost(was); b.blocks(8); loop(80); break;
    }
    /* is the number of voices the sound's (another program sets it) or the project's? */
    if (auto *q = param(p, "Voices")) if (p.getNumPrograms() > 2) {
        const float was = q->getValue(), to = was > 0.5f ? 0.0f : 1.0f; q->setValueNotifyingHost(to); b.blocks(8); loop(80); const auto set = q->getCurrentValueAsText();
        p.setCurrentProgram(2); b.blocks(8); loop(250); b.blocks(8); out << ",\"kept\":[" << esc(set) << "," << esc(q->getCurrentValueAsText()) << "]";
        q->setValueNotifyingHost(was); p.setCurrentProgram(0); b.blocks(8); loop(250);
    }
    const int np = juce::jmin(5, p.getNumPrograms()); int dear = -1; double most = 0; juce::String progs;
    juce::StringArray seen;
    for (int i = 0; i < np; i++) {
        const auto name = p.getProgramName(i).trim(); if (name.isEmpty() || name == "-") continue;
        p.setCurrentProgram(i); b.blocks(8); loop(250); b.blocks(20);
        for (int k = 5; k < argc; k++) { const auto a = juce::String::fromUTF8(argv[k]).replace("_", " "); if (auto *q = param(p, a.upToFirstOccurrenceOf("=", false, false))) { const auto val = a.fromFirstOccurrenceOf("=", false, false); if (val == "max") q->setValueNotifyingHost(1.0f); else if (val.startsWith("#")) q->setValueNotifyingHost(val.substring(1).getFloatValue()); } }
        b.blocks(8); loop(60);
        const auto r = v.run(top); progs << (progs.isEmpty() ? "" : ",") << "[" << esc(name) << "," << num(r.mean) << "," << juce::String(r.level, 4) << "]";
        if (r.mean > most) most = r.mean, dear = i;
    }
    out << ",\"prog\":[" << progs << "]";
    if (dear >= 0) { p.setCurrentProgram(dear); b.blocks(8); loop(250); b.blocks(20);
        for (int k = 5; k < argc; k++) { const auto a = juce::String::fromUTF8(argv[k]).replace("_", " "); if (auto *q = param(p, a.upToFirstOccurrenceOf("=", false, false))) if (a.endsWith("=max")) q->setValueNotifyingHost(1.0f); }
        b.blocks(8); loop(60); out << ",\"top\":" << esc(p.getProgramName(dear)) << ",\"dear\":" << series(); }
    out << "}"; std::printf("%s\n", out.toRawUTF8()); std::fflush(stdout); std::_Exit(0);
}
