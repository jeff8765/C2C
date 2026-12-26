#!/bin/bash
# round-6 engine build, second version (troupes keep their target, decision log); normal priority (PC busy with other work; the link is one thread), nothing is installed
cd "$(dirname "$0")/Tools" || exit 1
export C2C_VERSION=v44.BETA.8419
export PATH="$PWD:$PATH"
cmd //c "_MakeDLL.bat FinalRelease build" > ../build6c_FinalRelease.log 2>&1
echo "exit=$?" >> ../build6c_FinalRelease.log
ls -la ../Build/FinalRelease/CvGameCoreDLL.dll ../Build/FinalRelease/CvGameCoreDLL.pdb
tail -4 ../build6c_FinalRelease.log
