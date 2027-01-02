/* DeepHost <plugin.vst3> <label> <part>
 * Loads a finished VST3 as a DAW does and looks for what the CPU bench (host.cpp) does not see. One part per start, so a crash
 * costs only its own part. Prints one line of JSON.
 *   memory   megabytes: one instance, a second one, the window, window opened and closed six times (does it grow?), handles
 *   sound    load in silence / with ten notes / after they have ended; does it fall silent; level; blocks of 64
 *   wild     every knob thrown about while notes play, at four sample rates and odd block sizes: NaN, far too loud, crash
 *   state    save, load into a fresh instance: which knobs come back different; how big the saved state is
 *   race     sound on its own thread while the window opens, closes and knobs move
 *   shot     the window as a picture
 *   unload   window opened and closed, the plugin let go and its file unloaded, all of it twice, then a clean end of the program
 * Linux also counts what the sound asks of the system inside processBlock: memory (new/malloc/free) and waiting locks. */
#include <juce_audio_processors/juce_audio_processors.h>
#include <juce_audio_utils/juce_audio_utils.h>
#include <juce_gui_basics/juce_gui_basics.h>
#include <atomic>
#include <chrono>
#include <cmath>
#include <thread>
#include <vector>
#include <algorithm>

static thread_local bool inSound = false;
static std::atomic<long> nAlloc{0}, nFree{0}, nLock{0};

#ifdef _WIN32
#include <windows.h>
#include <psapi.h>
#pragma comment(lib, "psapi.lib")
#pragma comment(lib, "user32.lib")
static double cpu() { FILETIME a, b, k, u; GetThreadTimes(GetCurrentThread(), &a, &b, &k, &u); auto f = [](FILETIME t) { return (double)(((unsigned long long)t.dwHighDateTime << 32) | t.dwLowDateTime) * 1e-7; }; return f(k) + f(u); }
static double mem() { PROCESS_MEMORY_COUNTERS_EX m{}; GetProcessMemoryInfo(GetCurrentProcess(), (PROCESS_MEMORY_COUNTERS *)&m, sizeof m); return m.PrivateUsage / 1048576.0; }
static int handles() { DWORD h = 0; GetProcessHandleCount(GetCurrentProcess(), &h); return (int)h; }
static int gdi() { return (int)GetGuiResources(GetCurrentProcess(), GR_GDIOBJECTS) + (int)GetGuiResources(GetCurrentProcess(), GR_USEROBJECTS); }
#else
#include <dlfcn.h>
#include <pthread.h>
#include <time.h>
#include <dirent.h>
#include <malloc.h>
static double cpu() { timespec t; clock_gettime(CLOCK_THREAD_CPUTIME_ID, &t); return t.tv_sec + t.tv_nsec * 1e-9; }
static double mem() { malloc_trim(0); FILE *f = fopen("/proc/self/smaps_rollup", "r"); char l[256]; double kb = 0, v; while (f && fgets(l, 256, f)) if (sscanf(l, "Private_Dirty: %lf", &v) == 1 || sscanf(l, "Anonymous: %lf", &v) == 1) kb = std::max(kb, v); if (f) fclose(f); return kb / 1024; }
static int handles() { int n = 0; if (DIR *d = opendir("/proc/self/fd")) { while (readdir(d)) n++; closedir(d); } return n; }
static int gdi() { return 0; }
/* the program's own malloc and lock stand before libc's for every library it loads (linked with -rdynamic) */
extern "C" {
void *__libc_malloc(size_t); void __libc_free(void *); void *__libc_calloc(size_t, size_t); void *__libc_realloc(void *, size_t);
void *malloc(size_t n) { if (inSound) nAlloc++; return __libc_malloc(n); }
void free(void *p) { if (inSound && p) nFree++; __libc_free(p); }
void *calloc(size_t a, size_t b) { if (inSound) nAlloc++; return __libc_calloc(a, b); }
void *realloc(void *p, size_t n) { if (inSound) nAlloc++; return __libc_realloc(p, n); }
static int (*realLock)(pthread_mutex_t *) = nullptr;
int pthread_mutex_lock(pthread_mutex_t *m) { if (!realLock) realLock = (int (*)(pthread_mutex_t *))dlsym(RTLD_NEXT, "pthread_mutex_lock"); if (inSound) nLock++; return realLock(m); }
}
static void quietX() { static int (*ignore)(void *, void *) = [](void *, void *) { return 0; }; if (void *h = dlopen("libX11.so.6", RTLD_NOW)) if (void *f = dlsym(h, "XSetErrorHandler")) ((void *(*)(int (*)(void *, void *)))f)(ignore); }
#endif
#ifdef _WIN32
static void quietX() {}
#endif

static double now() { return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count(); }
static void loop(int ms) { juce::MessageManager::getInstance()->runDispatchLoopUntil(ms); }
static void done() { std::fflush(stdout); std::_Exit(0); }

struct Host : juce::Component {
    Host() { setOpaque(true); }
    void paint(juce::Graphics &g) override { g.fillAll(juce::Colours::black); }
};

struct Plug {
    std::unique_ptr<juce::AudioPluginInstance> p;
    juce::AudioBuffer<float> buf;
    int size = 512; double rate = 48000, peak = 0, rms = 0; long bad = 0;
    void set(double r, int n) { rate = r; size = n; p->releaseResources(); p->setRateAndBufferSizeDetails(r, n); p->prepareToPlay(r, n); buf.setSize(juce::jmax(2, p->getTotalNumInputChannels(), p->getTotalNumOutputChannels()), n); }
    void block(juce::MidiBuffer m, int n) {
        juce::AudioBuffer<float> b(buf.getArrayOfWritePointers(), buf.getNumChannels(), n); b.clear();
        inSound = true; p->processBlock(b, m); inSound = false;
        double s = 0; const int ch = juce::jmin(2, p->getTotalNumOutputChannels());
        for (int c = 0; c < p->getTotalNumOutputChannels(); c++) for (int i = 0; i < n; i++) { const float v = b.getSample(c, i); if (!std::isfinite(v)) { bad++; continue; } peak = juce::jmax(peak, (double)std::abs(v)); if (c < ch) s += v * v; }
        rms = std::sqrt(s / juce::jmax(1, n * ch));
    }
    void run(double seconds) { for (int i = 0, k = (int)std::ceil(seconds * rate / size); i < k; i++) block({}, size); }
    double load(double seconds) { double c = cpu(); run(seconds); return (cpu() - c) / seconds * 100; }
    void notes(bool on, int n = 10) { juce::MidiBuffer m; for (int i = 0; i < n; i++) m.addEvent(on ? juce::MidiMessage::noteOn(1, 36 + i * 4, (juce::uint8)100) : juce::MidiMessage::noteOff(1, 36 + i * 4), 0); block(m, size); }
};

static juce::VST3PluginFormat format;
static juce::PluginDescription desc;
static const char *label = "", *part = "";
static void fail(juce::String e) { std::printf("{\"label\":\"%s\",\"part\":\"%s\",\"error\":\"%s\"}\n", label, part, e.replace("\"", "'").toRawUTF8()); std::fflush(stdout); std::_Exit(1); }
static std::unique_ptr<Plug> make() {
    juce::String e; auto r = std::make_unique<Plug>(); r->p = format.createInstanceFromDescription(desc, 48000, 512, e);
    if (!r->p) fail(e);
    r->p->enableAllBuses(); r->set(48000, 512); quietX(); return r;
}
/* instruments unpack their recordings in the background: wait until a note is heard (at most 20 s) */
static double ready(Plug &a) { const double t = now(); while (now() - t < 20) { a.notes(true); a.run(0.3); const bool on = a.rms > 1e-5; a.notes(false); loop(150); if (on) break; } a.run(1); return now() - t; }
static bool skip(juce::AudioProcessorParameter *q) { auto n = q->getName(64).toLowerCase(); return n.contains("midi cc") || n.contains("bypass") || n == "program"; }

int main(int argc, char **argv)
{
    if (argc < 4) return 2;
    juce::ScopedJuceInitialiser_GUI init; quietX();
    label = argv[2]; part = argv[3]; const juce::String what(part);
    juce::OwnedArray<juce::PluginDescription> found;
    format.findAllTypesForFile(found, juce::File::getCurrentWorkingDirectory().getChildFile(juce::String::fromUTF8(argv[1])).getFullPathName());
    if (found.isEmpty()) fail("no plugin found");
    desc = *found[0];
    juce::Random dice(4711);
    std::printf("# %s %s starts\n", label, part); std::fflush(stdout);

    if (what == "memory") {
        loop(200); double m0 = mem(), t = now(); auto a = make(); double made = now() - t; ready(*a);
        a->notes(true); a->run(1); a->notes(false); a->run(1); loop(1500); double m1 = mem();
        auto b = make(); ready(*b); b->notes(true); b->run(1); b->notes(false); b->run(1); loop(1500); double m2 = mem(); b.reset(); loop(500); double m3 = mem();
        Host host; host.setSize(1500, 900); host.addToDesktop(0); host.setVisible(true); loop(300); m3 = mem();
        double w[7] = {}, c[7] = {}; int h1 = 0, h2 = 0, g1 = 0, g2 = 0; double open = 0; int W = 0, H = 0;
        for (int i = 0; i < 7; i++) {
            t = now(); std::unique_ptr<juce::AudioProcessorEditor> ed(a->p->createEditorIfNeeded()); if (!ed) fail("no window");
            host.addAndMakeVisible(*ed); if (i == 0) { open = now() - t; } W = ed->getWidth(); H = ed->getHeight();
            for (int k = 0; k < (i == 0 ? 200 : 60); k++) { a->run(0.01); loop(25); }
            if (i == 0) loop(juce::SystemStats::getEnvironmentVariable("DEEP_WAIT", "0").getIntValue() * 1000);   /* (TIMEZONE and others go on preparing for half a minute) */
            w[i] = mem(); ed.reset(); loop(500); c[i] = mem();
            if (i == 1) { h1 = handles(); g1 = gdi(); } h2 = handles(); g2 = gdi();
        }
        std::printf("{\"label\":\"%s\",\"part\":\"memory\",\"load_s\":%.2f,\"one\":%.1f,\"second\":%.1f,\"back\":%.1f,\"window\":%.1f,\"closed\":%.1f,\"grow\":%.2f,\"handles\":%d,\"gdi\":%d,\"open_s\":%.2f,\"w\":%d,\"h\":%d}\n",
            label, made, m1 - m0, m2 - m1, m3 - m1, w[1] - m3, c[1] - m3, (c[6] - c[2]) / 4, h2 - h1, g2 - g1, open, W, H);
        done();
    }
    if (what == "sound") {
        auto a = make(); const double heard = ready(*a); a->run(12); double silent = a->load(5); double noise0 = a->rms;
        nAlloc = nFree = nLock = 0; double c0 = now(); a->notes(true); double play = a->load(5); double lv = a->rms; long al = nAlloc, fr = nFree, lk = nLock; juce::ignoreUnused(c0);
        a->peak = 0; a->run(1); double pk = a->peak; a->notes(false); a->run(30); double after = a->load(5), quiet = a->rms;
        nAlloc = nFree = nLock = 0; a->run(2); long als = nAlloc, lks = nLock;
        a->set(48000, 64); a->run(1); a->notes(true); std::vector<double> bt; for (int i = 0; i < 3000; i++) { double c = now(); a->block({}, 64); bt.push_back(now() - c); } std::sort(bt.begin(), bt.end());
        const double budget = 64 / 48000.0;
        std::printf("{\"label\":\"%s\",\"part\":\"sound\",\"silent\":%.2f,\"playing\":%.2f,\"after\":%.2f,\"noise0\":%.2e,\"rms\":%.2e,\"peak\":%.2f,\"quiet\":%.2e,\"med64\":%.1f,\"p99_64\":%.1f,\"alloc\":%ld,\"free\":%ld,\"lock\":%ld,\"alloc_silent\":%ld,\"lock_silent\":%ld,\"latency\":%d,\"bad\":%ld,\"heard_after_s\":%.1f}\n",
            label, silent, play, after, noise0, lv, pk, quiet, bt[bt.size() / 2] / budget * 100, bt[bt.size() * 99 / 100] / budget * 100, al, fr, lk, als, lks, a->p->getLatencySamples(), a->bad, heard);
        done();
    }
    if (what == "wild") {
        auto a = make(); ready(*a); auto params = a->p->getParameters(); std::vector<float> first; for (auto *q : params) first.push_back(q->getValue());
        const double rates[] = {44100, 48000, 96000, 192000}; const int sizes[] = {512, 37, 1024, 2048};
        double worst = 0; long bad = 0; juce::String where, loud; bool stuck = false; nAlloc = nFree = nLock = 0;
        const int many = juce::SystemStats::getEnvironmentVariable("DEEP_ROUNDS", "0").getIntValue();   /* (0: 24 at each rate; else as many at 48 kHz: what runs away only in a rare combination) */
        juce::StringArray over; double before = 0;
        for (int r = 0; r < 4; r++) {
            if (many > 0 && r != 1) continue;
            a->set(rates[r], sizes[r]); a->bad = 0; a->peak = 0;
            for (int round = 0; round < (many > 0 ? many : 24); round++) {
                if (many > 0) { if (a->peak > 30 || a->bad) { over.add(juce::String(round - 1) + ":" + juce::String(a->peak, 0)); a->set(rates[r], sizes[r]); } before = juce::jmax(before, a->peak); a->peak = 0; }
                for (auto *q : params) if (!skip(q) && dice.nextFloat() < 0.35f) { const float x = dice.nextFloat(); q->setValue(x < 0.15f ? 0.f : x > 0.85f ? 1.f : dice.nextFloat()); }
                a->notes(true, 6); a->run(0.12); juce::MidiBuffer m; m.addEvent(juce::MidiMessage::pitchWheel(1, dice.nextInt(16384)), 0); m.addEvent(juce::MidiMessage::controllerEvent(1, 1, dice.nextInt(128)), 0); m.addEvent(juce::MidiMessage::channelPressureChange(1, dice.nextInt(128)), 0);
                a->block(m, a->size); a->block({}, 1); a->run(0.08); a->notes(false, 6); a->run(0.05);
                if (a->bad && where.isEmpty()) where = juce::String(rates[r]) + " round " + juce::String(round);
                if (a->peak > worst) { worst = a->peak; loud = juce::String(rates[r]) + " round " + juce::String(round); }
            }
            bad += a->bad;
        }
        long al = nAlloc, lk = nLock;
        for (int i = 0; i < params.size(); i++) if (!skip(params[i])) params[i]->setValue(first[(size_t)i]);
        a->set(48000, 512); a->bad = 0; a->run(20); stuck = a->bad > 0; a->notes(true); a->peak = 0; a->run(1);
        std::printf("{\"label\":\"%s\",\"part\":\"wild\",\"bad\":%ld,\"where\":\"%s\",\"peak\":%.1f,\"loud\":\"%s\",\"stays_broken\":%s,\"peak_after\":%.3f,\"alloc\":%ld,\"lock\":%ld,\"params\":%d,\"over30\":%d,\"rounds\":\"%s\"}\n",
            label, bad, where.toRawUTF8(), worst, loud.toRawUTF8(), stuck ? "true" : "false", a->peak, al, lk, params.size(), over.size(), over.joinIntoString(" ", 0, 12).toRawUTF8());
        done();
    }
    if (what == "state") {
        auto a = make(); auto pa = a->p->getParameters(); a->run(0.3); loop(200); juce::MemoryBlock s0; a->p->getStateInformation(s0);
        for (auto *q : pa) if (!skip(q)) q->setValueNotifyingHost(dice.nextFloat());
        a->run(0.5); loop(500); a->run(0.2); std::vector<float> want; for (auto *q : pa) { const int n = q->getNumSteps(); const float v = q->getValue(); want.push_back(n > 1 && n < 1000 ? std::round(v * (n - 1)) / (n - 1) : v); }
        juce::MemoryBlock s; a->p->getStateInformation(s);
        auto b = make(); b->run(0.2); b->p->setStateInformation(s.getData(), (int)s.getSize()); b->run(0.5); loop(500); b->run(0.2); auto pb = b->p->getParameters();
        int off = 0; juce::String names; for (int i = 0; i < juce::jmin(pa.size(), pb.size()); i++) if (!skip(pa[i]) && std::abs(pb[i]->getValue() - want[(size_t)i]) > 0.004f) { off++; if (off <= 8) names << pa[i]->getName(40) << " " << juce::String(want[(size_t)i], 3) << ">" << juce::String(pb[i]->getValue(), 3) << "; "; }
        juce::MemoryBlock s2; b->p->getStateInformation(s2);
        /* rubbish instead of a saved state must not take the DAW down */
        juce::MemoryBlock junk; for (int i = 0; i < 300; i++) { char ch = (char)dice.nextInt(256); junk.append(&ch, 1); } b->p->setStateInformation(junk.getData(), (int)junk.getSize()); b->run(0.2);
        juce::MemoryBlock half(s.getData(), s.getSize() / 2); b->p->setStateInformation(half.getData(), (int)half.getSize()); b->run(0.2);
        std::printf("{\"label\":\"%s\",\"part\":\"state\",\"off\":%d,\"names\":\"%s\",\"kb0\":%.1f,\"kb\":%.1f,\"kb2\":%.1f,\"params\":%d}\n", label, off, names.replace("\"", "'").replace("\\", "/").toRawUTF8(), s0.getSize() / 1024.0, s.getSize() / 1024.0, s2.getSize() / 1024.0, pa.size());
        done();
    }
    if (what == "race") {
        auto a = make(); auto params = a->p->getParameters(); std::atomic<bool> stop{false};
        std::thread sound([&] { int i = 0; while (!stop) { if (i % 40 == 0) a->notes(true, 5); if (i % 40 == 20) a->notes(false, 5); a->block({}, 512); i++; std::this_thread::sleep_for(std::chrono::milliseconds(4)); } });
        Host host; host.setSize(1500, 900); host.addToDesktop(0); host.setVisible(true);
        for (int i = 0; i < 12; i++) {
            std::unique_ptr<juce::AudioProcessorEditor> ed(a->p->createEditorIfNeeded()); if (!ed) break; host.addAndMakeVisible(*ed);
            for (int k = 0; k < 20; k++) { for (int j = 0; j < 6; j++) { auto *q = params[dice.nextInt(juce::jmax(1, params.size()))]; if (!skip(q)) q->setValueNotifyingHost(dice.nextFloat()); } loop(30); }
            if (i % 3 == 1) { juce::MemoryBlock s; a->p->getStateInformation(s); a->p->setStateInformation(s.getData(), (int)s.getSize()); }
            if (i % 3 == 2 && a->p->getNumPrograms() > 1) a->p->setCurrentProgram(dice.nextInt(a->p->getNumPrograms()));
            ed.reset(); loop(20);
        }
        stop = true; sound.join();
        std::printf("{\"label\":\"%s\",\"part\":\"race\",\"ok\":true,\"bad\":%ld}\n", label, a->bad); done();
    }
    if (what == "shot") {   /* the window as a picture: <label>.png (DEEP_WAIT seconds after opening) */
        auto a = make(); Host host; host.setSize(1900, 1200); host.addToDesktop(0); host.setVisible(true); std::unique_ptr<juce::AudioProcessorEditor> ed(a->p->createEditorIfNeeded()); host.addAndMakeVisible(*ed);
        loop(1000 * juce::jmax(3, juce::SystemStats::getEnvironmentVariable("DEEP_WAIT", "3").getIntValue()));
        auto im = ed->createComponentSnapshot(ed->getLocalBounds()); auto f = juce::File::getCurrentWorkingDirectory().getChildFile(juce::String(label) + ".png"); f.deleteFile(); juce::FileOutputStream o(f); juce::PNGImageFormat().writeImageToStream(im, o); o.flush();
        std::printf("{\"label\":\"%s\",\"part\":\"shot\",\"w\":%d,\"h\":%d}\n", label, im.getWidth(), im.getHeight()); done();
    }
    if (what == "unload") {
        double worst = 0;
        for (int i = 0; i < 2; i++) {
            auto a = make(); a->notes(true); a->run(0.5);
            { Host host; host.setSize(1500, 900); host.addToDesktop(0); host.setVisible(true); std::unique_ptr<juce::AudioProcessorEditor> ed(a->p->createEditorIfNeeded()); if (ed) host.addAndMakeVisible(*ed);
              for (int k = 0; k < 30; k++) { a->run(0.02); loop(25); } double t = now(); ed.reset(); worst = juce::jmax(worst, now() - t); }
            double t = now(); a.reset(); worst = juce::jmax(worst, now() - t); loop(300);
        }
        /* the window closed at once, before its pictures are ready */
        { auto a = make(); for (int i = 0; i < 3; i++) { std::unique_ptr<juce::AudioProcessorEditor> ed(a->p->createEditorIfNeeded()); loop(5); double t = now(); ed.reset(); worst = juce::jmax(worst, now() - t); } double t = now(); a.reset(); worst = juce::jmax(worst, now() - t); }
        std::printf("{\"label\":\"%s\",\"part\":\"unload\",\"slowest_close_s\":%.2f}\n", label, worst); std::fflush(stdout);
        return 0;   /* (on purpose the long way out: statics of the plugin go now) */
    }
    return 2;
}
