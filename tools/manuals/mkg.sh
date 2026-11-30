#!/bin/bash
# mk.sh <repo-dir> <plugin target> <juce dir option name>  -> builds /tmp/zs_<target>/ManShot
set -e
repo=$1; tgt=$2; opt=$3; w=/tmp/mg_$tgt; b=/tmp/mgb_$tgt
mkdir -p $w
cat > $w/CMakeLists.txt <<EOT
cmake_minimum_required(VERSION 3.22)
project(ZW LANGUAGES C CXX)
add_subdirectory($repo repo)
add_executable(ManShot /home/claude/tools/man/manshot.cpp)
target_include_directories(ManShot PRIVATE \$<TARGET_PROPERTY:$tgt,INCLUDE_DIRECTORIES> $repo/src /home/claude/audit)
target_compile_definitions(ManShot PRIVATE \$<TARGET_PROPERTY:$tgt,COMPILE_DEFINITIONS>)
target_compile_features(ManShot PRIVATE cxx_std_17)
target_link_libraries(ManShot PRIVATE $tgt)
EOT
export CXXFLAGS="-DJUCE_USE_XRANDR=0 -DJUCE_USE_XINERAMA=0 -DJUCE_USE_XCURSOR=0 -DJUCE_USE_XCOMPOSITE=0 -DJUCE_USE_XSHM=0 -DJUCE_ALSA=0 -DJUCE_JACK=0"
[ -f $b/build.ninja ] || cmake -S $w -B $b -G Ninja -DCMAKE_BUILD_TYPE=Debug -DCMAKE_CXX_FLAGS_DEBUG=-O1 -D$opt=/home/claude/juce-8.0.9 > $b.cfg.log 2>&1 || { grep -i -A3 error $b.cfg.log | head -20; exit 1; }
cmake --build $b --target ManShot -j2 2>&1 | grep -E 'error|Error|FAILED' -A3 | head -40
ls -la $b/ManShot >/dev/null && echo BUILT
