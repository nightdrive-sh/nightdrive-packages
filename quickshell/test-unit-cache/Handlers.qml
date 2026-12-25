import QtQuick
Item { signal go(int a); onGo: console.warn("OUT args=" + arguments.length + arguments[0]); Component.onCompleted: go(3) }
