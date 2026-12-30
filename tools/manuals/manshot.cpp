/* (local tool, not committed) a plugin's manual pictures: manshot <outdir> [program]
   writes full.png (the editor) and sections.json (each section's area and name tab, in full.png's pixels) */
#include <juce_audio_processors/juce_audio_processors.h>
#include <juce_audio_utils/juce_audio_utils.h>
#define private public
#define protected public
#include "SectionZoom.h"
#undef private
#undef protected
#include <fstream>
#include <functional>
juce::AudioProcessor *JUCE_CALLTYPE createPluginFilter();
static szoom::Shade *findShade(juce::Component &c)
{
    for (auto *k : c.getChildren()) {
        if (auto *s = dynamic_cast<szoom::Shade *>(k)) return s;
        if (auto *s = findShade(*k)) return s;
    }
    return nullptr;
}
static void fireTimers(juce::Component &c)
{
    if (auto *t = dynamic_cast<juce::Timer *>(&c)) t->timerCallback();
    for (auto *k : c.getChildren()) fireTimers(*k);
}
int main(int argc, char **argv)
{
    juce::ScopedJuceInitialiser_GUI gui;
    std::unique_ptr<juce::AudioProcessor> p(createPluginFilter());
    p->setPlayConfigDetails(0, 2, 48000, 256);
    p->prepareToPlay(48000, 256);
    if (argc > 2) p->setCurrentProgram(std::atoi(argv[2]));
    std::unique_ptr<juce::AudioProcessorEditor> ed(p->createEditorIfNeeded());
    {   juce::AudioBuffer<float> b(2, 256); juce::MidiBuffer m;
        for (int i = 0; i < 8; ++i) { b.clear(); p->processBlock(b, m); }
        for (int i = 0; i < 4; ++i) fireTimers(*ed); }
    juce::String out = argv[1];
    auto *sh = findShade(*ed);
    float sc = juce::jmax(1.0f, 1800.0f / (float)ed->getWidth());
    if (sh != nullptr) sc = juce::jmax(sc, 1.0f / sh->driver.scale());
    sc = juce::jmin(sc, 3600.0f / (float)ed->getWidth());
    auto img = ed->createComponentSnapshot(ed->getLocalBounds(), true, sc);
    if (getenv("TIPALL")) {                 /* every control's tooltip, and how many have a line */
        juce::TooltipWindow *tw = nullptr;
        for (auto *k : ed->getChildren()) if (auto *t = dynamic_cast<juce::TooltipWindow *>(k)) tw = t;
        int all = 0, lined = 0;
        std::function<void(juce::Component &)> walk = [&](juce::Component &k) {
            for (auto *ch : k.getChildren()) {
                if (ch == tw) continue;
                auto t = tw ? tw->getTipFor(*ch) : juce::String();
                if (t.isNotEmpty()) { ++all; if (t.containsChar('\n')) ++lined; printf("TIP %s\n", t.replace("\n", " | ").toRawUTF8()); }
                walk(*ch);
            }
        };
        walk(*ed);
        printf("TIPS %d with a line of %d\n", lined, all);
    }
    if (auto *at = getenv("TIPAT")) {        /* TIPAT=x,y (fractions of the editor): the tooltip there, into tip.png */
        auto xy = juce::StringArray::fromTokens(at, ",", "");
        juce::Point<int> pt((int)(xy[0].getFloatValue() * ed->getWidth()), (int)(xy[1].getFloatValue() * ed->getHeight()));
        juce::TooltipWindow *tw = nullptr;
        for (auto *k : ed->getChildren()) if (auto *t = dynamic_cast<juce::TooltipWindow *>(k)) tw = t;
        juce::Component *c = nullptr;
        if (xy[0].startsWith("#") && tw) {      /* #n: the n-th control that has a tooltip, at its centre */
            int want = xy[0].substring(1).getIntValue(), n = 0;
            std::function<void(juce::Component &)> walk = [&](juce::Component &k) {
                for (auto *ch : k.getChildren()) {
                    if (c) return;
                    if (ch != tw && ch->isVisible() && tw->getTipFor(*ch).containsChar('\n') && n++ == want) { c = ch; pt = ed->getLocalPoint(ch, ch->getLocalBounds().getCentre()); return; }
                    walk(*ch);
                }
            };
            walk(*ed);
        } else c = ed->getComponentAt(pt);
        if (tw && c) {
            auto txt = tw->getTipFor(*c);
            printf("tip at %d,%d on %s: %s\n", pt.x, pt.y, typeid(*c).name(), txt.toRawUTF8());
            tw->displayTip(ed->localPointToGlobal(pt), txt);
            auto im2 = ed->createComponentSnapshot(ed->getLocalBounds(), true, sc);
            juce::File f(juce::String(argv[1]) + "/tip.png"); f.deleteFile(); juce::FileOutputStream o(f);
            juce::PNGImageFormat().writeImageToStream(im2, o);
        }
    }
    { juce::File f(out + "/full.png"); f.deleteFile(); juce::FileOutputStream o(f); juce::PNGImageFormat().writeImageToStream(img, o); }
    std::ofstream js((out + "/sections.json").toStdString());
    js << "{\"w\":" << img.getWidth() << ",\"h\":" << img.getHeight() << ",\"sections\":[";
    if (sh != nullptr) {
        auto &d = sh->driver;
        int n = 0;
        for (auto &s : d.getSections()) {
            auto a = ed->getLocalArea(&d.panel, s.area) * sc, t = ed->getLocalArea(&d.panel, s.tab) * sc;
            js << (n++ ? "," : "") << "{\"area\":[" << a.getX() << "," << a.getY() << "," << a.getWidth() << "," << a.getHeight()
               << "],\"tab\":[" << t.getX() << "," << t.getY() << "," << t.getWidth() << "," << t.getHeight() << "]}";
        }
    }
    js << "]}\n";
    std::printf("%d x %d, %s\n", img.getWidth(), img.getHeight(), sh ? "zoom" : "no zoom");
    return 0;
}
