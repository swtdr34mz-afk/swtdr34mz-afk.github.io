#include <vector>
#include <algorithm>
/* CpuHost <plugin.vst3> <label> [warm|full] [picture.png]
 * Loads a finished VST3 as a DAW does and prints one line of JSON: the processor load (percent of one core) of the sound
 * and of the open window. "window" numbers (idle, notes, one, ten) are the whole process without the time
 * spent in processBlock; "base" is the same with no window open, so subtract it. */
#include <juce_audio_processors/juce_audio_processors.h>
#include <juce_audio_utils/juce_audio_utils.h>
#include <juce_gui_basics/juce_gui_basics.h>
#include <chrono>
#include <cmath>
#ifdef _WIN32
#include <windows.h>
static double cpu() { FILETIME a, b, k, u; GetProcessTimes(GetCurrentProcess(), &a, &b, &k, &u); auto f = [](FILETIME t) { return (double)(((unsigned long long)t.dwHighDateTime << 32) | t.dwLowDateTime) * 1e-7; }; return f(k) + f(u); }
#else
#include <sys/resource.h>
#include <unistd.h>
#include <dlfcn.h>
static double cpu() { rusage u; getrusage(RUSAGE_SELF, &u); return u.ru_utime.tv_sec + u.ru_stime.tv_sec + 1e-6 * (u.ru_utime.tv_usec + u.ru_stime.tv_usec); }
#endif
/* Linux without a window manager: X errors are not fatal */
static void quietX()
{
#ifdef __linux__
    static int (*ignore)(void *, void *) = [](void *, void *) { return 0; };
    if (void *h = dlopen("libX11.so.6", RTLD_NOW)) if (void *f = dlsym(h, "XSetErrorHandler")) ((void *(*)(int (*)(void *, void *)))f)(ignore);
#endif
}
static double now() { return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count(); }
static void loop(int ms) { juce::MessageManager::getInstance()->runDispatchLoopUntil(ms); }

struct Host : juce::Component {
    Host() { setOpaque(true); }
    void paint(juce::Graphics &g) override { g.fillAll(juce::Colours::black); }
    void childBoundsChanged(juce::Component *c) override { setSize(c->getWidth(), c->getHeight()); }
};

struct Bench {
    std::unique_ptr<juce::AudioPluginInstance> p;
    juce::AudioBuffer<float> buf;
    double guiSeconds = 5; juce::String version;
    void blocks(int n, juce::MidiBuffer m = {}) { for (int i = 0; i < n; i++) { buf.clear(); p->processBlock(buf, m); m.clear(); } }
    double audio(int n = 560) { double c = cpu(); blocks(n); return (cpu() - c) / (n * 512 / 48000.0) * 100; }
    void chord(bool on) { juce::MidiBuffer m; for (int i = 0; i < 6; i++) m.addEvent(on ? juce::MidiMessage::noteOn(1, 40 + i * 5, (juce::uint8)100) : juce::MidiMessage::noteOff(1, 40 + i * 5), i); blocks(1, m); }
    double gui(std::function<void(int)> f) {
        double t0 = now(), g = 0; int i = 0;
        while (now() - t0 < guiSeconds) {
            double s = now(); blocks(3); f(i++);
            double c0 = cpu(); do loop(2); while (now() - s < 0.032);
            g += cpu() - c0;
        }
        return g / (now() - t0) * 100;
    }
};

#include "voices.h"

int main(int argc, char **argv)
{
    if (argc < 3) return 2;
    juce::ScopedJuceInitialiser_GUI init;
    quietX();
    const bool warm = argc > 3 && juce::String(argv[3]) == "warm";
    auto b = std::make_unique<Bench>();
    juce::VST3PluginFormat format;
    juce::OwnedArray<juce::PluginDescription> found;
    auto file = juce::File::getCurrentWorkingDirectory().getChildFile(juce::String::fromUTF8(argv[1]));
    format.findAllTypesForFile(found, file.getFullPathName());
    auto fail = [&](juce::String e) { std::printf("{\"label\":\"%s\",\"error\":\"%s\"}\n", argv[2], e.replace("\"", "'").toRawUTF8()); std::fflush(stdout); std::_Exit(1); };
    if (found.isEmpty()) fail("no plugin found");
    juce::String error;
    b->p = format.createInstanceFromDescription(*found[0], 48000, 512, error);
    if (!b->p) fail(error);
    auto &p = *b->p;
    quietX();
    p.enableAllBuses();
    p.setRateAndBufferSizeDetails(48000, 512);
    p.prepareToPlay(48000, 512);
    b->buf.setSize(juce::jmax(2, p.getTotalNumInputChannels(), p.getTotalNumOutputChannels()), 512);
    b->blocks(100);
    b->version = found[0]->version;
    if (argc > 4 && juce::String(argv[3]) == "voices") voicesMode(*b, argc, argv);
    double silent = 0, playing = 0, base = 0;
    if (!warm) { silent = b->audio(); b->chord(true); playing = b->audio(); b->chord(false); b->blocks(600); b->guiSeconds = 2; base = b->gui([](int) {}); b->guiSeconds = 5; }

    double t = now(), c = cpu();
    std::unique_ptr<juce::AudioProcessorEditor> ed(p.createEditorIfNeeded());
    if (!ed) fail("no window");
    quietX();
    static Host host; host.addAndMakeVisible(*ed); host.setSize(ed->getWidth(), ed->getHeight()); host.setVisible(true);
    host.addToDesktop(0); host.setTopLeftPosition(0, 0); quietX(); host.toFront(true); quietX();
    double openWall = now() - t;
    loop(warm ? 2500 : 4000);
    double openCpu = cpu() - c;
    if (warm) {   /* the first start: the welcome card must not cover the panel in the measurement */
        for (auto &f : juce::File::getSpecialLocation(juce::File::userApplicationDataDirectory).findChildFiles(juce::File::findFiles, true, "welcome.txt")) f.replaceWithText("seen");
        std::fflush(stdout); std::_Exit(0); }
    if (ed->isResizable() && ed->getWidth() < 1500) {   /* a small screen (GitHub's machines) opens it small: a usual size */
        const int w = ed->getWidth(), h = ed->getHeight(); const int to = w > h ? 1500 : w * 900 / h;
        ed->setSize(to, (int)std::lround((double)to * h / w)); loop(2000);
    }
    /* some panels render their parts in the background after opening: wait until that is done (at most 45 s) */
    double busy = now(); for (int calm = 0; calm < 8 && now() - busy < juce::SystemStats::getEnvironmentVariable("CPU_WAIT", "240").getDoubleValue();) { double c1 = cpu(), t1 = now(); loop(400); calm = (cpu() - c1) / (now() - t1) < 0.3 ? calm + 1 : 0; }
    busy = now() - busy - 3.2;
    const int W = ed->getWidth(), H = ed->getHeight();

    /* the knobs to move: continuous, automatable, no MIDI controllers, nothing global */
    juce::Array<juce::AudioProcessorParameter *> knobs; juce::AudioProcessorParameter *one = nullptr;
    juce::StringArray skip{"midi cc", "bypass", "program", "preset", "scene", "light", "voices", "quality", "volume", "master", "tempo", "bpm", "tune", "zoom", "size", "vcm"};
    for (auto *q : p.getParameters()) {
        auto n = q->getName(64).toLowerCase(); bool s = q->isDiscrete() || q->isBoolean() || (q->getNumSteps() > 1 && q->getNumSteps() < 20) || !q->isAutomatable();
        for (auto &k : skip) s = s || n.contains(k);
        if (s) continue;
        knobs.add(q); if (one == nullptr && n.contains("cutoff")) one = q;
    }
    if (one == nullptr) for (auto *q : knobs) { auto n = q->getName(64).toLowerCase(); if (n.contains("freq") || n.contains("filter")) { one = q; break; } }
    if (one == nullptr && knobs.size() > 0) one = knobs[0];
    juce::Array<juce::AudioProcessorParameter *> ten; for (int i = 0; i < juce::jmin(10, knobs.size()); i++) ten.add(knobs[i * knobs.size() / juce::jmin(10, knobs.size())]);
    juce::Array<float> was; for (auto *q : ten) was.add(q->getValue()); float w1 = one ? one->getValue() : 0;
    auto move = [](juce::AudioProcessorParameter *q, int i) { q->setValue(0.5f + 0.4f * std::sin((float)i * 0.1f)); };

    if (argc > 4) {
        const auto to = juce::String(argv[4]).quoted();
#if JUCE_WINDOWS
        auto cmd = "powershell -NoProfile -ExecutionPolicy Bypass -File tools\\cpu\\host\\shot.ps1 " + to;
#elif JUCE_MAC
        auto cmd = "screencapture -x " + to;
#else
        auto cmd = "import -window root " + to;
#endif
        if (std::system(cmd.toRawUTF8()) != 0) std::fprintf(stderr, "no picture\n");
    }
    double idle = b->gui([](int) {});
    b->chord(true); double notes = b->gui([](int) {});
    double oneK = b->gui([&](int i) { if (one) move(one, i); }); if (one) one->setValue(w1);
    double tenK = b->gui([&](int i) { for (int k = 0; k < ten.size(); k++) move(ten[k], i + k * 7); });
    for (int k = 0; k < ten.size(); k++) ten[k]->setValue(was[k]);
    b->chord(false); b->blocks(300); loop(800);
    double dragCpu = -1, dragWall = -1, dragMax = -1, dragMed = -1; std::vector<double> steps;
    if (ed->isResizable()) {
        c = cpu(); t = now();
        for (int i = 1; i <= 30; i++) { int w = W - i * 6; double s0 = now(); ed->setSize(w, (int)std::lround((double)w * H / W)); loop(20); steps.push_back(now() - s0); }
        dragWall = now() - t; dragCpu = cpu() - c;
        for (auto d : steps) std::fprintf(stderr, "%.0f ", d * 1000);
        std::sort(steps.begin(), steps.end()); dragMax = steps.back(); dragMed = steps[steps.size() / 2];
        ed->setSize(W, H); loop(900);   /* (the size is remembered: as it was) */
    }
    std::printf("{\"label\":\"%s\",\"w\":%d,\"h\":%d,\"silent\":%.1f,\"playing\":%.1f,\"open_s\":%.2f,\"open_cpu\":%.2f,\"busy_s\":%.1f,\"base\":%.1f,\"idle\":%.1f,\"notes\":%.1f,\"one\":%.1f,\"ten\":%.1f,\"drag_s\":%.2f,\"drag_cpu\":%.2f,\"drag_max\":%.3f,\"drag_med\":%.3f,\"knobs\":%d,\"knob\":\"%s\"}\n",
        argv[2], W, H, silent, playing, openWall, openCpu, busy, base, idle, notes, oneK, tenK, dragWall, dragCpu, dragMax, dragMed, knobs.size(), one ? one->getName(40).replace("\"", "").toRawUTF8() : "");
    std::fflush(stdout); std::_Exit(0);
}
