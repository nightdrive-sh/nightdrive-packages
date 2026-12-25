#!/bin/bash
# run.sh QS: the test config without the cache, with it cold and warm; the same output each time
set -u; H=$(mktemp -d); T=$H/t; cp -r "$(dirname "$0")" $T
run() { env HOME=$H XDG_RUNTIME_DIR=$H QT_QPA_PLATFORM=offscreen QT_QPA_PLATFORMTHEME=generic DBUS_SESSION_BUS_ADDRESS=unix:path=$H/no "$@" timeout 10 $QS --no-color -p $T --log-rules "quickshell.unitcache.debug=true;qt.qml.diskcache.debug=true" > $H/out 2>&1; grep -E "OUT|ERROR|END|caused" $H/out | sed 's/.*OUT /OUT /'; }
QS=$1; run QML_DISABLE_DISK_CACHE=1 >$H/none; run A=1 >$H/cold; cp $H/out $H/coldlog; run A=1 >$H/warm; cp $H/out $H/warmlog
cat $H/none; [ $(grep -c OUT $H/none) -gt 20 ] || echo TOO FEW LINES; for w in cold warm; do cmp $H/none $H/$w && echo "$w same"; diff $H/none $H/$w; done
echo cold: $(grep -oE "Compiled|Loaded \"?qs|Not caching.*|Missing time" $H/coldlog | sort | uniq -c); echo warm: $(grep -oE "Compiled|Loaded \"?qs|Not caching.*|Missing time" $H/warmlog | sort | uniq -c)
# damaged, truncated and foreign files, an edit with the same mtime, and an unwritable directory
U=$H/.cache/quickshell/qml-units; i=0; for f in $U/*; do i=$((i+1)); case $((i%3)) in 0) truncate -s 100 $f;; 1) printf 'XXXX' | dd of=$f bs=1 seek=600 conv=notrunc 2>/dev/null;; 2) :>$f;; esac; done
run A=1 >$H/dmg; cmp $H/none $H/dmg && echo "damaged same"
touch -r $T/sub/Lazy.qml $H/ref; sed -i 's/"hello"/"HELLO"/' $T/sub/Lazy.qml; touch -r $H/ref $T/sub/Lazy.qml; run A=1 | grep lazy
# an edit while it runs: the reload shows it; then a syntax error, reported as without the cache
(sleep 2; sed -i 's/"HELLO"/"AGAIN"/' $T/sub/Lazy.qml; sleep 2; echo 'Item {' >> $T/sub/Box.qml) & (cd $T; run STAY=1 | grep -E "lazy|caused|late"); wait
run A=1 >$H/bad1; run QML_DISABLE_DISK_CACHE=1 >$H/bad2; cat $H/bad1; cmp $H/bad1 $H/bad2 && echo "errors same"; cp "$(dirname "$0")/sub/Box.qml" $T/sub/
touch -d '40 days ago' $U/old; echo >> $T/sub/Lazy.qml; run A=1 >/dev/null; [ -e $U/old ] && echo "NOT PRUNED"
rm -rf $U; chmod 500 $H/.cache/quickshell; run A=1 | grep -c OUT; chmod 700 $H/.cache/quickshell; rm -rf $H
